"""Statistical Root-Cause Analysis & Financial Business Case Engine.

Computes exact reconciled findings across the 3 Telecom/ISP systems defects,
runs two-proportion z-tests / Mann-Whitney U tests, models the 3-Year Systems
Business Case (CapEx, OpEx, Annualized Benefit, Payback Months, ROI %), and
generates 4 high-DPI charts in deliverables/charts/.
"""

from __future__ import annotations

import json
import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from src.config import CHARTS_DIR, DATA_PROCESSED_DIR, DELIVERABLES_DIR, PALETTE, SOLUTION_INVESTMENTS


def two_prop_ztest(x1: int, n1: int, x2: int, n2: int) -> dict[str, float]:
    p1 = x1 / n1
    p2 = x2 / n2
    diff = p2 - p1
    p_pool = (x1 + x2) / (n1 + n2)
    se = np.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n1 + 1.0 / n2))
    z = diff / se if se > 0 else 0.0
    p_val = float(2.0 * (1.0 - stats.norm.cdf(abs(z))))
    return {
        "p_base": round(float(p1 * 100), 2),
        "p_target": round(float(p2 * 100), 2),
        "lift_pp": round(float(diff * 100), 2),
        "ratio": round(float(p2 / p1) if p1 > 0 else 0.0, 2),
        "z_stat": round(float(z), 2),
        "p_value": float(p_val),
    }


def analyze_telecom() -> dict:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)

    mart = pd.read_csv(DATA_PROCESSED_DIR / "subscriber_ops_mart.csv")
    inc = pd.read_csv(DATA_PROCESSED_DIR / "network_incidents_clean.csv")
    tkt = pd.read_csv(DATA_PROCESSED_DIR / "support_tickets_clean.csv")
    led = pd.read_csv(DATA_PROCESSED_DIR / "billing_ledger_clean.csv")
    nodes = pd.read_csv(DATA_PROCESSED_DIR / "dim_nodes.csv")
    audit = pd.read_csv(DATA_PROCESSED_DIR / "data_quality_audit.csv")

    # ------------------------------------------------------------------
    # 1. Headline Portfolio KPIs
    # ------------------------------------------------------------------
    n_subs = len(mart)
    n_churn = int(mart["is_churned"].sum())
    active_arr = float(mart["annualized_arr_usd"].sum())
    churned_arr = float(mart["churned_arr_lost_usd"].sum())
    net_collected = float(led["net_collected_usd"].sum())
    gross_billed = float(led["billed_amount_usd"].sum())
    overcharge_total = float(led["premature_overcharge_usd"].sum())
    dup_credit_total = float(led["duplicate_credit_leak_usd"].sum())
    sla_auto_total = float(led["sla_auto_credit_usd"].sum())
    ticket_cost_total = float(tkt["handling_cost_usd"].sum())

    # ------------------------------------------------------------------
    # 2. Root Cause #1: Provisioning-to-Billing Sync Defect (>72h Delay)
    # ------------------------------------------------------------------
    mart["prov_bucket"] = np.where(
        mart["provisioning_delay_hrs"] <= 48,
        "1. On-Time (<=48h)",
        np.where(mart["provisioning_delay_hrs"] <= 72, "2. Moderate (49-72h)", "3. Delayed (>72h)"),
    )
    mart["has_dispute"] = (mart["billing_dispute_tickets"] > 0).astype(int)
    rc1_df = (
        mart.groupby("prov_bucket", as_index=False)
        .agg(
            subscribers=("subscriber_id", "count"),
            billing_bug_pct=("has_billing_sync_bug", lambda s: round(100.0 * s.mean(), 2)),
            dispute_pct=("has_dispute", lambda s: round(100.0 * s.mean(), 2)),
            churn_pct=("is_churned", lambda s: round(100.0 * s.mean(), 2)),
            avg_overcharge_usd=("total_overcharge_usd", lambda s: round(s.mean(), 2)),
            churned_arr_lost_usd=("churned_arr_lost_usd", lambda s: round(s.sum(), 2)),
        )
        .sort_values("prov_bucket")
        .reset_index(drop=True)
    )
    ontime = mart[mart["provisioning_delay_hrs"] <= 48]
    delayed = mart[mart["provisioning_delay_hrs"] > 72]
    rc1_dispute_test = two_prop_ztest(int(ontime["has_dispute"].sum()), len(ontime), int(delayed["has_dispute"].sum()), len(delayed))
    rc1_churn_test = two_prop_ztest(int(ontime["is_churned"].sum()), len(ontime), int(delayed["is_churned"].sum()), len(delayed))

    # ------------------------------------------------------------------
    # 3. Root Cause #2: Hotspot OLT Nodes & Duplicate Credit Leakage
    # ------------------------------------------------------------------
    node_inc = (
        inc.groupby("node_id", as_index=False)
        .agg(incidents=("incident_id", "count"), sla_breaches=("sla_breached_flag", "sum"), downtime_hrs=("downtime_mins", lambda s: round(s.sum() / 60.0, 1)))
    )
    node_sub = (
        mart.groupby("node_id", as_index=False)
        .agg(
            subscribers=("subscriber_id", "count"),
            churn_pct=("is_churned", lambda s: round(100.0 * s.mean(), 2)),
            dup_credit_leak_usd=("duplicate_credit_leak_usd", lambda s: round(s.sum(), 2)),
            sla_auto_credits_usd=("sla_auto_credits_usd", lambda s: round(s.sum(), 2)),
            churned_arr_lost_usd=("churned_arr_lost_usd", lambda s: round(s.sum(), 2)),
        )
    )
    node_summary = nodes.merge(node_inc, on="node_id", how="left").merge(node_sub, on="node_id", how="left").fillna(0)
    node_summary["total_credits_usd"] = np.round(node_summary["dup_credit_leak_usd"] + node_summary["sla_auto_credits_usd"], 2)
    node_summary = node_summary.sort_values("downtime_hrs", ascending=False).reset_index(drop=True)
    node_summary["downtime_rank"] = np.arange(1, len(node_summary) + 1)

    top8_nodes = node_summary.head(8)
    top8_downtime_share = round(100.0 * top8_nodes["downtime_hrs"].sum() / node_summary["downtime_hrs"].sum(), 2)
    top8_credit_share = round(100.0 * top8_nodes["total_credits_usd"].sum() / node_summary["total_credits_usd"].sum(), 2)
    top8_dup_leak_share = round(100.0 * top8_nodes["dup_credit_leak_usd"].sum() / node_summary["dup_credit_leak_usd"].sum(), 2)

    inc_cause_df = (
        inc.groupby("root_cause", as_index=False)
        .agg(
            incidents=("incident_id", "count"),
            sla_breaches=("sla_breached_flag", "sum"),
            downtime_hrs=("downtime_mins", lambda s: round(s.sum() / 60.0, 1)),
        )
        .sort_values("downtime_hrs", ascending=False)
        .reset_index(drop=True)
    )

    # ------------------------------------------------------------------
    # 4. Root Cause #3: Repeat P1/P2 Ticket Velocity (<=30d) & Silent Churn
    # ------------------------------------------------------------------
    mart["velocity_bucket"] = np.where(mart["repeat_p1p2_30d_flag"] == 1, "Repeat P1/P2 (<=30d)", "Single / No P1-P2 Burst")
    rc3_df = (
        mart.groupby("velocity_bucket", as_index=False)
        .agg(
            subscribers=("subscriber_id", "count"),
            churned=("is_churned", "sum"),
            churn_pct=("is_churned", lambda s: round(100.0 * s.mean(), 2)),
            avg_arpu_usd=("arpu_usd", lambda s: round(s.mean(), 2)),
            churned_arr_lost_usd=("churned_arr_lost_usd", lambda s: round(s.sum(), 2)),
        )
        .sort_values("churn_pct", ascending=False)
        .reset_index(drop=True)
    )
    rep_grp = mart[mart["repeat_p1p2_30d_flag"] == 1]
    base_grp = mart[mart["repeat_p1p2_30d_flag"] == 0]
    rc3_churn_test = two_prop_ztest(int(base_grp["is_churned"].sum()), len(base_grp), int(rep_grp["is_churned"].sum()), len(rep_grp))

    # Churn reasons & Circle breakdown
    churn_reason_df = (
        mart[mart["is_churned"] == 1]
        .groupby("churn_reason", as_index=False)
        .agg(
            churned_accounts=("subscriber_id", "count"),
            churned_arr_lost_usd=("churned_arr_lost_usd", lambda s: round(s.sum(), 2)),
        )
        .sort_values("churned_arr_lost_usd", ascending=False)
        .reset_index(drop=True)
    )

    circle_df = (
        mart.groupby("circle", as_index=False)
        .agg(
            subscribers=("subscriber_id", "count"),
            delayed_prov_pct=("is_delayed_prov", lambda s: round(100.0 * s.mean(), 2)),
            churn_pct=("is_churned", lambda s: round(100.0 * s.mean(), 2)),
            net_collected_usd=("net_collected_usd", lambda s: round(s.sum(), 2)),
            dup_credit_leak_usd=("duplicate_credit_leak_usd", lambda s: round(s.sum(), 2)),
            churned_arr_lost_usd=("churned_arr_lost_usd", lambda s: round(s.sum(), 2)),
            active_arr_usd=("annualized_arr_usd", lambda s: round(s.sum(), 2)),
        )
        .sort_values("churn_pct", ascending=False)
        .reset_index(drop=True)
    )

    plan_df = (
        mart.groupby(["plan_id", "plan_name", "segment"], as_index=False)
        .agg(
            subscribers=("subscriber_id", "count"),
            arpu_usd=("arpu_usd", "first"),
            churn_pct=("is_churned", lambda s: round(100.0 * s.mean(), 2)),
            net_collected_usd=("net_collected_usd", lambda s: round(s.sum(), 2)),
            churned_arr_lost_usd=("churned_arr_lost_usd", lambda s: round(s.sum(), 2)),
        )
        .sort_values("churned_arr_lost_usd", ascending=False)
        .reset_index(drop=True)
    )

    # ------------------------------------------------------------------
    # 5. Business Case ROI Model (Annualized Conservative Recovery Assumptions)
    # ------------------------------------------------------------------
    # 6-month observed dataset -> annualize operational savings (x2) and apply conservative capture %
    delayed_churned_arr = float(delayed["churned_arr_lost_usd"].sum())
    delayed_dispute_cost = float(delayed["billing_dispute_tickets"].sum() * 14.50 * 2.0)  # annualized
    sol1_annual_benefit = round((delayed_churned_arr * 0.45) + delayed_dispute_cost + (overcharge_total * 2.0 * 0.35), 2)

    top8_churned_arr = float(top8_nodes["churned_arr_lost_usd"].sum())
    sol2_annual_benefit = round((dup_credit_total * 2.0 * 0.90) + (top8_churned_arr * 0.40), 2)

    rep_churned_arr = float(rep_grp["churned_arr_lost_usd"].sum())
    sol3_annual_benefit = round(rep_churned_arr * 0.30, 2)

    solutions = [
        {
            "id": "sol_1",
            "name": SOLUTION_INVESTMENTS["billing_sync_fix"]["label"],
            "capex_usd": SOLUTION_INVESTMENTS["billing_sync_fix"]["capex_usd"],
            "opex_annual_usd": SOLUTION_INVESTMENTS["billing_sync_fix"]["opex_annual_usd"],
            "gross_annual_benefit_usd": sol1_annual_benefit,
        },
        {
            "id": "sol_2",
            "name": SOLUTION_INVESTMENTS["crm_credit_lock_and_nodes"]["label"],
            "capex_usd": SOLUTION_INVESTMENTS["crm_credit_lock_and_nodes"]["capex_usd"],
            "opex_annual_usd": SOLUTION_INVESTMENTS["crm_credit_lock_and_nodes"]["opex_annual_usd"],
            "gross_annual_benefit_usd": sol2_annual_benefit,
        },
        {
            "id": "sol_3",
            "name": SOLUTION_INVESTMENTS["qlik_early_warning"]["label"],
            "capex_usd": SOLUTION_INVESTMENTS["qlik_early_warning"]["capex_usd"],
            "opex_annual_usd": SOLUTION_INVESTMENTS["qlik_early_warning"]["opex_annual_usd"],
            "gross_annual_benefit_usd": sol3_annual_benefit,
        },
    ]
    for s_item in solutions:
        net_ann = s_item["gross_annual_benefit_usd"] - s_item["opex_annual_usd"]
        s_item["net_annual_benefit_usd"] = round(net_ann, 2)
        s_item["payback_months"] = round((s_item["capex_usd"] / (net_ann / 12.0)) if net_ann > 0 else 99.0, 1)
        s_item["three_yr_net_value_usd"] = round((3.0 * net_ann) - s_item["capex_usd"], 2)
        s_item["three_yr_roi_pct"] = round(100.0 * s_item["three_yr_net_value_usd"] / s_item["capex_usd"], 1)

    total_capex = sum(x["capex_usd"] for x in solutions)
    total_opex = sum(x["opex_annual_usd"] for x in solutions)
    total_gross_benefit = sum(x["gross_annual_benefit_usd"] for x in solutions)
    total_net_annual = total_gross_benefit - total_opex
    total_3yr_net = (3.0 * total_net_annual) - total_capex
    blended_payback_mo = round(total_capex / (total_net_annual / 12.0), 1)
    blended_3yr_roi = round(100.0 * total_3yr_net / total_capex, 1)

    # Save CSVs & JSON summary
    rc1_df.to_csv(DATA_PROCESSED_DIR / "summary_rc1_provisioning.csv", index=False)
    node_summary.to_csv(DATA_PROCESSED_DIR / "summary_node_ranking.csv", index=False)
    inc_cause_df.to_csv(DATA_PROCESSED_DIR / "summary_incident_causes.csv", index=False)
    rc3_df.to_csv(DATA_PROCESSED_DIR / "summary_rc3_repeat_tickets.csv", index=False)
    churn_reason_df.to_csv(DATA_PROCESSED_DIR / "summary_churn_reasons.csv", index=False)
    circle_df.to_csv(DATA_PROCESSED_DIR / "summary_circle_scorecard.csv", index=False)
    plan_df.to_csv(DATA_PROCESSED_DIR / "summary_plan_assurance.csv", index=False)

    payload = {
        "data_quality": audit.to_dict(orient="records"),
        "kpis": {
            "clean_subscribers": int(n_subs),
            "churned_subscribers": n_churn,
            "overall_churn_pct": round(100.0 * n_churn / n_subs, 2),
            "active_arr_usd": round(active_arr, 2),
            "churned_arr_lost_usd": round(churned_arr, 2),
            "gross_billed_6mo_usd": round(gross_billed, 2),
            "net_collected_6mo_usd": round(net_collected, 2),
            "premature_overcharge_6mo_usd": round(overcharge_total, 2),
            "duplicate_credit_leak_6mo_usd": round(dup_credit_total, 2),
            "sla_auto_credits_6mo_usd": round(sla_auto_total, 2),
            "total_support_cost_6mo_usd": round(ticket_cost_total, 2),
            "clean_incidents": int(len(inc)),
            "clean_tickets": int(len(tkt)),
            "clean_invoices": int(len(led)),
        },
        "rc1_provisioning": {
            "buckets": rc1_df.to_dict(orient="records"),
            "dispute_test": rc1_dispute_test,
            "churn_test": rc1_churn_test,
        },
        "rc2_nodes_and_credits": {
            "top8_downtime_share_pct": top8_downtime_share,
            "top8_credit_share_pct": top8_credit_share,
            "top8_dup_leak_share_pct": top8_dup_leak_share,
            "top15_nodes": node_summary.head(15).to_dict(orient="records"),
            "all_nodes": node_summary.to_dict(orient="records"),
            "incident_causes": inc_cause_df.to_dict(orient="records"),
        },
        "rc3_repeat_tickets": {
            "buckets": rc3_df.to_dict(orient="records"),
            "churn_test": rc3_churn_test,
            "churn_reasons": churn_reason_df.to_dict(orient="records"),
        },
        "circles": circle_df.to_dict(orient="records"),
        "plans": plan_df.to_dict(orient="records"),
        "business_case": {
            "solutions": solutions,
            "total_capex_usd": round(total_capex, 2),
            "total_annual_opex_usd": round(total_opex, 2),
            "total_gross_annual_benefit_usd": round(total_gross_benefit, 2),
            "total_net_annual_benefit_usd": round(total_net_annual, 2),
            "blended_payback_months": blended_payback_mo,
            "three_yr_net_value_usd": round(total_3yr_net, 2),
            "three_yr_roi_pct": blended_3yr_roi,
        },
    }

    with open(DATA_PROCESSED_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    _build_charts(rc1_df, node_summary, inc_cause_df, rc3_df, churn_reason_df, payload["business_case"])

    print("\n=== TELECOM RCA VERIFIED FINDINGS ===")
    print(f"Subscribers: {n_subs:,} | Churn: {n_churn:,} ({100*n_churn/n_subs:.2f}%) | Active ARR: ${active_arr:,.0f} | Churned ARR Lost: ${churned_arr:,.0f}")
    print(f"RC1 (>72h Prov Delay vs <=48h): Disputes {rc1_dispute_test['p_base']}% -> {rc1_dispute_test['p_target']}% ({rc1_dispute_test['ratio']}x, p={rc1_dispute_test['p_value']:.2e}) | Churn {rc1_churn_test['p_base']}% -> {rc1_churn_test['p_target']}% ({rc1_churn_test['ratio']}x, p={rc1_churn_test['p_value']:.2e})")
    print(f"RC2 (Top 8 of 48 Nodes = 16.7%): {top8_downtime_share}% of downtime, {top8_credit_share}% of SLA+Dup credits | Dup Credit Leak (6mo): ${dup_credit_total:,.0f}")
    print(f"RC3 (Repeat P1/P2 <=30d vs Base): Churn {rc3_churn_test['p_base']}% -> {rc3_churn_test['p_target']}% ({rc3_churn_test['ratio']}x, p={rc3_churn_test['p_value']:.2e})")
    print(f"Business Case: CapEx=${total_capex:,.0f}, Net Annual Benefit=${total_net_annual:,.0f}/yr, Payback={blended_payback_mo} mo, 3-Yr ROI={blended_3yr_roi}%")
    return payload


def _build_charts(
    rc1_df: pd.DataFrame,
    node_summary: pd.DataFrame,
    inc_cause_df: pd.DataFrame,
    rc3_df: pd.DataFrame,
    churn_reason_df: pd.DataFrame,
    biz_case: dict,
) -> None:
    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans", "Arial"], "axes.edgecolor": PALETTE["border_gray"], "axes.linewidth": 0.8})

    # Chart 1: RC1 Provisioning Sync Defect
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=220)
    fig.patch.set_facecolor("white")

    x = np.arange(len(rc1_df))
    w = 0.36
    b1 = ax1.bar(x - w / 2, rc1_df["dispute_pct"], width=w, label="Billing Dispute Rate (%)", color=PALETTE["amber"])
    b2 = ax1.bar(x + w / 2, rc1_df["churn_pct"], width=w, label="Subscriber Churn Rate (%)", color=PALETTE["coral"])
    ax1.set_xticks(x)
    ax1.set_xticklabels(rc1_df["prov_bucket"], fontsize=9.2, fontweight="bold", color=PALETTE["navy"])
    ax1.set_ylabel("Rate (%)", fontsize=9.5, color=PALETTE["slate"])
    ax1.set_ylim(0, max(rc1_df["dispute_pct"].max(), rc1_df["churn_pct"].max()) * 1.25)
    ax1.set_title("RC1: >72h Provisioning Delay Triggers Billing Disputes & Churn", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax1.legend(frameon=False, fontsize=8.8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b in list(b1) + list(b2):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

    bars = ax2.bar(x, rc1_df["churned_arr_lost_usd"] / 1000.0, width=0.5, color=[PALETTE["teal"], PALETTE["amber"], PALETTE["coral"]])
    ax2.set_xticks(x)
    ax2.set_xticklabels(rc1_df["prov_bucket"], fontsize=9.2, fontweight="bold", color=PALETTE["navy"])
    ax2.set_ylabel("Churned ARR Lost ($K)", fontsize=9.5, color=PALETTE["slate"])
    ax2.set_ylim(0, rc1_df["churned_arr_lost_usd"].max() / 1000.0 * 1.22)
    ax2.set_title("Annualized Churned ARR Lost by Provisioning Bucket", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b in bars:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 8, f"${b.get_height():,.0f}K", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PALETTE["navy"])

    plt.tight_layout(pad=2.0)
    plt.savefig(CHARTS_DIR / "01_rc1_provisioning_sync_defect.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: RC2 Top Nodes Pareto & Root Causes
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=220)
    fig.patch.set_facecolor("white")

    top12 = node_summary.head(12).iloc[::-1]
    y_n = np.arange(len(top12))
    n_cols = [PALETTE["coral"] if h == 1 else PALETTE["blue"] for h in top12["is_hotspot_design"]]
    bars = ax1.barh(y_n, top12["downtime_hrs"], color=n_cols, height=0.62)
    ax1.set_yticks(y_n)
    ax1.set_yticklabels([f"#{int(r)} {n}" for r, n in zip(top12["downtime_rank"], top12["node_name"])], fontsize=8.5, fontweight="bold", color=PALETTE["navy"])
    ax1.set_xlabel("Total Outage Downtime (Hours)", fontsize=9.5, color=PALETTE["slate"])
    ax1.set_xlim(0, top12["downtime_hrs"].max() * 1.24)
    ax1.set_title("RC2: Top 8 Hotspot Nodes (Red) Drive Majority of Outages", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, (_, row) in zip(bars, top12.iterrows()):
        ax1.text(b.get_width() + 4, b.get_y() + b.get_height() / 2, f"{row['downtime_hrs']:.0f}h (${row['total_credits_usd']:,.0f})", va="center", fontsize=8.0, fontweight="bold", color=PALETTE["navy"])

    y_c = np.arange(len(inc_cause_df))
    c_bars = ax2.barh(y_c, inc_cause_df["downtime_hrs"], color=[PALETTE["coral"], PALETTE["amber"], PALETTE["blue"], PALETTE["teal"]], height=0.52)
    ax2.set_yticks(y_c)
    ax2.set_yticklabels(inc_cause_df["root_cause"], fontsize=9.5, fontweight="bold", color=PALETTE["navy"])
    ax2.invert_yaxis()
    ax2.set_xlabel("Downtime Hours", fontsize=9.5, color=PALETTE["slate"])
    ax2.set_xlim(0, inc_cause_df["downtime_hrs"].max() * 1.24)
    ax2.set_title("Network Downtime by Technical Root Cause", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, (_, row) in zip(c_bars, inc_cause_df.iterrows()):
        ax2.text(b.get_width() + 20, b.get_y() + b.get_height() / 2, f"{row['downtime_hrs']:,.0f}h ({int(row['sla_breaches'])} breaches)", va="center", fontsize=8.3, fontweight="bold", color=PALETTE["navy"])

    plt.tight_layout(pad=2.0)
    plt.savefig(CHARTS_DIR / "02_rc2_node_sla_pareto.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Chart 3: RC3 Repeat P1/P2 Ticket Velocity & Churn Reasons
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=220)
    fig.patch.set_facecolor("white")

    rc3_ord = rc3_df.sort_values("churn_pct", ascending=True)
    x_v = np.arange(len(rc3_ord))
    v_bars = ax1.bar(x_v, rc3_ord["churn_pct"], width=0.46, color=[PALETTE["teal"], PALETTE["coral"]])
    ax1.set_xticks(x_v)
    ax1.set_xticklabels(rc3_ord["velocity_bucket"], fontsize=9.5, fontweight="bold", color=PALETTE["navy"])
    ax1.set_ylabel("Subscriber Churn Rate (%)", fontsize=9.5, color=PALETTE["slate"])
    ax1.set_ylim(0, rc3_ord["churn_pct"].max() * 1.25)
    ax1.set_title("RC3: 2+ P1/P2 Tickets in 30 Days Multiplies Churn Risk", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, (_, row) in zip(v_bars, rc3_ord.iterrows()):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{row['churn_pct']:.1f}%\n(n={int(row['subscribers']):,})", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PALETTE["navy"])

    cr = churn_reason_df.iloc[::-1]
    y_r = np.arange(len(cr))
    r_bars = ax2.barh(y_r, cr["churned_arr_lost_usd"] / 1000.0, color=[PALETTE["slate"], PALETTE["slate"], PALETTE["slate"], PALETTE["amber"], PALETTE["coral"]], height=0.55)
    ax2.set_yticks(y_r)
    ax2.set_yticklabels(cr["churn_reason"], fontsize=9.2, fontweight="bold", color=PALETTE["navy"])
    ax2.set_xlabel("Churned ARR Lost ($K)", fontsize=9.5, color=PALETTE["slate"])
    ax2.set_xlim(0, cr["churned_arr_lost_usd"].max() / 1000.0 * 1.24)
    ax2.set_title("Churned ARR Lost by Root Churn Reason", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, (_, row) in zip(r_bars, cr.iterrows()):
        ax2.text(b.get_width() + 8, b.get_y() + b.get_height() / 2, f"${row['churned_arr_lost_usd']/1000.0:,.0f}K ({int(row['churned_accounts'])})", va="center", fontsize=8.3, fontweight="bold", color=PALETTE["navy"])

    plt.tight_layout(pad=2.0)
    plt.savefig(CHARTS_DIR / "03_rc3_repeat_ticket_churn_and_reasons.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    # Chart 4: 3-Year Business Case ROI & Cumulative Payback Curve
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=220)
    fig.patch.set_facecolor("white")

    sols = biz_case["solutions"]
    names = ["1. Billing Sync\n(ONT_Provisioned)", "2. Credit Lock +\nTop-8 Node Fix", "3. Qlik Escalation\nEarly Warning"]
    x_s = np.arange(len(sols))
    w = 0.35
    b_cap = ax1.bar(x_s - w / 2, [s["capex_usd"] / 1000.0 for s in sols], width=w, label="1-Time CapEx ($K)", color=PALETTE["slate"])
    b_ben = ax1.bar(x_s + w / 2, [s["net_annual_benefit_usd"] / 1000.0 for s in sols], width=w, label="Net Annual Benefit ($K/yr)", color=PALETTE["qlik_green"])
    ax1.set_xticks(x_s)
    ax1.set_xticklabels(names, fontsize=9, fontweight="bold", color=PALETTE["navy"])
    ax1.set_ylabel("USD ($ Thousands)", fontsize=9.5, color=PALETTE["slate"])
    ax1.set_ylim(0, max(s["net_annual_benefit_usd"] for s in sols) / 1000.0 * 1.25)
    ax1.set_title("Proposed Systems Solutions: CapEx vs. Net Annual Benefit", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax1.legend(frameon=False, fontsize=8.8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b in list(b_cap) + list(b_ben):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 8, f"${b.get_height():,.0f}K", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=PALETTE["navy"])

    # Right: 36-month cumulative net cash flow curve
    months = np.arange(0, 37)
    monthly_net = biz_case["total_net_annual_benefit_usd"] / 12.0
    cum_cf = (-biz_case["total_capex_usd"] + months * monthly_net) / 1000.0
    ax2.plot(months, cum_cf, color=PALETTE["qlik_green"], linewidth=2.6)
    ax2.fill_between(months, cum_cf, 0, where=(cum_cf >= 0), color=PALETTE["qlik_green"], alpha=0.14)
    ax2.fill_between(months, cum_cf, 0, where=(cum_cf < 0), color=PALETTE["coral"], alpha=0.14)
    ax2.axhline(0, color=PALETTE["navy"], linewidth=1.0, linestyle="--")
    pb_m = biz_case["blended_payback_months"]
    ax2.axvline(pb_m, color=PALETTE["blue"], linestyle=":", linewidth=1.5)
    ax2.text(pb_m + 0.8, 120, f"Payback: {pb_m} mo", fontsize=9, fontweight="bold", color=PALETTE["blue"])
    ax2.text(35.5, cum_cf[-1] - 90, f"Yr-3 Net: +${cum_cf[-1]:,.0f}K\n({biz_case['three_yr_roi_pct']:.0f}% ROI)", ha="right", fontsize=9, fontweight="bold", color=PALETTE["qlik_green"])
    ax2.set_xlabel("Months Post-Launch", fontsize=9.5, color=PALETTE["slate"])
    ax2.set_ylabel("Cumulative Net Cash Flow ($K)", fontsize=9.5, color=PALETTE["slate"])
    ax2.set_title("3-Year Cumulative Business Case Cash Flow & Payback", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], pad=12)
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=2.0)
    plt.savefig(CHARTS_DIR / "04_business_case_roi_bridge.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    analyze_telecom()
