"""Compute Nielsen Sports-style Quality Index (QI), Equivalent Media Value (EMV),
Blended CPM, CPE, ROI Multiples, statistical uplift tests, and publication-ready charts.
"""

from __future__ import annotations

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from scipy import stats

from src.config import (
    CHARTS_DIR,
    DATA_PROCESSED_DIR,
    DATA_RAW_DIR,
    OTT_CPM_BENCHMARK_INR,
    PALETTE,
    ROI_FAIR_MIN,
    ROI_HIGH_BARGAIN_MIN,
    SOCIAL_CPE_BENCHMARK_INR,
    TV_30S_SPOT_BENCHMARK_INR,
    TV_BENCHMARK_REACH_M,
)


def classify_verdict(roi: float) -> str:
    if roi >= ROI_HIGH_BARGAIN_MIN:
        return "High-ROI Bargain"
    if roi >= ROI_FAIR_MIN:
        return "Fair Market Value"
    return "Overpriced / Under-Leveraged"


def compute_match_exposure_metrics(
    exposure_df: pd.DataFrame,
    matches_df: pd.DataFrame,
    asset_tiers_df: pd.DataFrame,
    sponsors_df: pd.DataFrame,
    franchises_df: pd.DataFrame,
) -> pd.DataFrame:
    df = (
        exposure_df
        .merge(matches_df, on="match_id", how="left")
        .merge(
            asset_tiers_df[["asset_id", "asset_name", "asset_group", "prominence_weight"]],
            on="asset_id",
            how="left",
        )
        .merge(
            sponsors_df[["sponsor_id", "brand_name", "category", "annual_fee_cr", "is_bundled_digital"]],
            on="sponsor_id",
            how="left",
        )
        .merge(
            franchises_df[["franchise_id", "franchise_name", "market_tier", "made_playoffs"]],
            on="franchise_id",
            how="left",
        )
    )

    df["clutter_discount"] = 1.0 / (1.0 + 0.12 * (df["clutter_count"] - 1.0))
    df["live_multiplier"] = 0.65 + 0.35 * df["live_play_share"]
    df["leverage_factor"] = 0.85 + 0.30 * df["closeness_index"] + np.where(df["is_playoff"] == 1, 0.15, 0.0)

    raw_qi = (
        df["prominence_weight"]
        * df["clarity_score"]
        * df["clutter_discount"]
        * df["live_multiplier"]
        * df["leverage_factor"]
    )
    df["quality_index"] = np.clip(raw_qi, 0.05, 1.00) * 100.0

    # Platform EMVs (in INR Crores; 1 Cr = 1e7 INR)
    tv_30s_rate_cr = TV_30S_SPOT_BENCHMARK_INR / 1e7
    df["tv_emv_cr"] = (
        (df["raw_tv_seconds"] / 30.0)
        * (df["quality_index"] / 100.0)
        * tv_30s_rate_cr
        * (df["tv_reach_millions"] / TV_BENCHMARK_REACH_M)
    )
    df["ott_quality_impressions_m"] = df["ott_brand_impressions_m"] * (df["quality_index"] / 100.0)
    df["ott_emv_cr"] = (df["ott_quality_impressions_m"] * OTT_CPM_BENCHMARK_INR) / 10000.0
    df["social_emv_cr"] = (df["social_engagements_k"] * SOCIAL_CPE_BENCHMARK_INR) / 10000.0
    df["total_emv_cr"] = df["tv_emv_cr"] + df["ott_emv_cr"] + df["social_emv_cr"]

    df["tv_quality_impressions_m"] = (
        df["tv_reach_millions"] * (df["raw_tv_seconds"] / 45.0) * (df["quality_index"] / 100.0)
    )
    df["total_quality_impressions_m"] = (
        df["tv_quality_impressions_m"] + df["ott_quality_impressions_m"] + (df["social_mentions_k"] / 1000.0)
    )

    return df


def summarize_sponsors(
    enriched_df: pd.DataFrame,
    sponsors_df: pd.DataFrame,
    asset_tiers_df: pd.DataFrame,
    franchises_df: pd.DataFrame,
    survey_df: pd.DataFrame,
) -> pd.DataFrame:
    agg = (
        enriched_df.groupby("sponsor_id", as_index=False)
        .agg(
            matches_played=("match_id", "count"),
            playoff_matches=("is_playoff", "sum"),
            total_raw_tv_sec=("raw_tv_seconds", "sum"),
            avg_quality_index=("quality_index", "mean"),
            avg_clarity=("clarity_score", "mean"),
            avg_clutter=("clutter_count", "mean"),
            tv_quality_impressions_m=("tv_quality_impressions_m", "sum"),
            ott_quality_impressions_m=("ott_quality_impressions_m", "sum"),
            total_quality_impressions_m=("total_quality_impressions_m", "sum"),
            social_mentions_k=("social_mentions_k", "sum"),
            social_engagements_k=("social_engagements_k", "sum"),
            tv_emv_cr=("tv_emv_cr", "sum"),
            ott_emv_cr=("ott_emv_cr", "sum"),
            social_emv_cr=("social_emv_cr", "sum"),
            total_emv_cr=("total_emv_cr", "sum"),
        )
    )

    summary = (
        sponsors_df
        .merge(franchises_df[["franchise_id", "franchise_name", "market_tier", "made_playoffs"]], on="franchise_id", how="left")
        .merge(asset_tiers_df[["asset_id", "asset_name", "asset_group"]], on="asset_id", how="left")
        .merge(agg, on="sponsor_id", how="left")
        .merge(survey_df, on="sponsor_id", how="left")
    )

    summary["net_value_surplus_cr"] = summary["total_emv_cr"] - summary["annual_fee_cr"]
    summary["roi_multiple"] = summary["total_emv_cr"] / summary["annual_fee_cr"]
    summary["blended_cpm_inr"] = (summary["annual_fee_cr"] * 10000.0) / summary["total_quality_impressions_m"]
    summary["cpe_inr"] = (summary["annual_fee_cr"] * 10000.0) / summary["social_engagements_k"]
    summary["digital_emv_share_pct"] = ((summary["ott_emv_cr"] + summary["social_emv_cr"]) / summary["total_emv_cr"]) * 100.0
    summary["deal_verdict"] = summary["roi_multiple"].apply(classify_verdict)
    summary["recommended_fair_fee_cr"] = summary["total_emv_cr"] / 1.75  # Target 1.75x fair market multiple

    return summary.sort_values("roi_multiple", ascending=False).reset_index(drop=True)


def summarize_franchises(enriched_df: pd.DataFrame, sponsor_summary: pd.DataFrame, franchises_df: pd.DataFrame) -> pd.DataFrame:
    sp_agg = (
        sponsor_summary.groupby("franchise_id", as_index=False)
        .agg(
            active_sponsors=("sponsor_id", "count"),
            total_sponsorship_rev_cr=("annual_fee_cr", "sum"),
            total_emv_delivered_cr=("total_emv_cr", "sum"),
            avg_roi_multiple=("roi_multiple", "mean"),
            avg_blended_cpm_inr=("blended_cpm_inr", "mean"),
            avg_aided_recall_pct=("aided_recall_pct", "mean"),
            avg_intent_lift_pct=("purchase_intent_lift_pct", "mean"),
            total_quality_impressions_m=("total_quality_impressions_m", "sum"),
            total_engagements_k=("social_engagements_k", "sum"),
        )
    )

    match_agg = (
        enriched_df.groupby(["franchise_id", "is_playoff"], as_index=False)["total_emv_cr"]
        .mean()
        .pivot(index="franchise_id", columns="is_playoff", values="total_emv_cr")
        .rename(columns={0: "avg_league_match_emv_cr", 1: "avg_playoff_match_emv_cr"})
        .reset_index()
    )

    fran = (
        franchises_df
        .merge(sp_agg, on="franchise_id", how="left")
        .merge(match_agg, on="franchise_id", how="left")
    )
    fran["emv_to_fee_ratio"] = fran["total_emv_delivered_cr"] / fran["total_sponsorship_rev_cr"]
    fran["playoff_emv_uplift_pct"] = (
        (fran["avg_playoff_match_emv_cr"] - fran["avg_league_match_emv_cr"]) / fran["avg_league_match_emv_cr"] * 100.0
    )
    return fran.sort_values("emv_to_fee_ratio", ascending=False).reset_index(drop=True)


def summarize_asset_tiers(sponsor_summary: pd.DataFrame, asset_tiers_df: pd.DataFrame) -> pd.DataFrame:
    agg = (
        sponsor_summary.groupby("asset_id", as_index=False)
        .agg(
            contract_count=("sponsor_id", "count"),
            avg_fee_cr=("annual_fee_cr", "mean"),
            avg_emv_cr=("total_emv_cr", "mean"),
            avg_roi_multiple=("roi_multiple", "mean"),
            avg_quality_index=("avg_quality_index", "mean"),
            avg_blended_cpm_inr=("blended_cpm_inr", "mean"),
            avg_cpe_inr=("cpe_inr", "mean"),
            avg_aided_recall_pct=("aided_recall_pct", "mean"),
            avg_intent_lift_pct=("purchase_intent_lift_pct", "mean"),
        )
    )
    return asset_tiers_df.merge(agg, on="asset_id", how="left").sort_values("avg_roi_multiple", ascending=False).reset_index(drop=True)


def run_statistical_tests(enriched_df: pd.DataFrame, sponsor_summary: pd.DataFrame) -> dict:
    # 1. Playoff vs League match EMV per sponsor-appearance
    league_emv = enriched_df.loc[enriched_df["is_playoff"] == 0, "total_emv_cr"]
    playoff_emv = enriched_df.loc[enriched_df["is_playoff"] == 1, "total_emv_cr"]
    t_stat_po, p_val_po = stats.ttest_ind(playoff_emv, league_emv, equal_var=False, alternative="greater")
    u_stat_po, u_pval_po = stats.mannwhitneyu(playoff_emv, league_emv, alternative="greater")

    # 2. Digital-bundled vs Unbundled deals ROI multiple & Purchase Intent Lift
    bundled = sponsor_summary[sponsor_summary["is_bundled_digital"] == 1]
    unbundled = sponsor_summary[sponsor_summary["is_bundled_digital"] == 0]
    t_stat_bd, p_val_bd = stats.ttest_ind(bundled["roi_multiple"], unbundled["roi_multiple"], equal_var=False, alternative="greater")
    t_stat_intent, p_val_intent = stats.ttest_ind(
        bundled["purchase_intent_lift_pct"], unbundled["purchase_intent_lift_pct"], equal_var=False, alternative="greater"
    )

    # 3. Category saturation vs aided recall correlation
    cat_counts = sponsor_summary["category"].value_counts().rename("cat_sponsor_count")
    cat_merged = sponsor_summary.merge(cat_counts, on="category")
    corr_sat, p_sat = stats.pearsonr(cat_merged["cat_sponsor_count"], cat_merged["aided_recall_pct"])

    return {
        "playoff_vs_league_emv": {
            "league_mean_cr": round(float(league_emv.mean()), 3),
            "playoff_mean_cr": round(float(playoff_emv.mean()), 3),
            "uplift_pct": round(float((playoff_emv.mean() / league_emv.mean() - 1.0) * 100.0), 1),
            "welch_t_stat": round(float(t_stat_po), 3),
            "welch_p_value": float(f"{p_val_po:.3e}"),
            "mann_whitney_p_value": float(f"{u_pval_po:.3e}"),
        },
        "digital_bundle_vs_unbundled": {
            "bundled_count": int(len(bundled)),
            "unbundled_count": int(len(unbundled)),
            "bundled_mean_roi": round(float(bundled["roi_multiple"].mean()), 2),
            "unbundled_mean_roi": round(float(unbundled["roi_multiple"].mean()), 2),
            "roi_welch_t_stat": round(float(t_stat_bd), 3),
            "roi_p_value": round(float(p_val_bd), 5),
            "bundled_mean_intent_lift_pct": round(float(bundled["purchase_intent_lift_pct"].mean()), 1),
            "unbundled_mean_intent_lift_pct": round(float(unbundled["purchase_intent_lift_pct"].mean()), 1),
            "intent_p_value": round(float(p_val_intent), 5),
        },
        "category_saturation_vs_recall": {
            "pearson_r": round(float(corr_sat), 3),
            "p_value": round(float(p_sat), 4),
        },
        "portfolio_totals": {
            "total_contracts": int(len(sponsor_summary)),
            "total_annual_spend_cr": round(float(sponsor_summary["annual_fee_cr"].sum()), 2),
            "total_emv_cr": round(float(sponsor_summary["total_emv_cr"].sum()), 2),
            "portfolio_roi_multiple": round(float(sponsor_summary["total_emv_cr"].sum() / sponsor_summary["annual_fee_cr"].sum()), 2),
            "median_roi_multiple": round(float(sponsor_summary["roi_multiple"].median()), 2),
            "weighted_blended_cpm_inr": round(
                float((sponsor_summary["annual_fee_cr"].sum() * 10000.0) / sponsor_summary["total_quality_impressions_m"].sum()), 1
            ),
            "weighted_cpe_inr": round(
                float((sponsor_summary["annual_fee_cr"].sum() * 10000.0) / sponsor_summary["social_engagements_k"].sum()), 1
            ),
        },
    }


def setup_chart_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": PALETTE["border_gray"],
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "font.family": "DejaVu Sans",
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
        }
    )


def generate_charts(
    sponsor_summary: pd.DataFrame,
    asset_summary: pd.DataFrame,
    franchise_summary: pd.DataFrame,
    enriched_df: pd.DataFrame,
) -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    setup_chart_style()

    # 1. ROI Multiple & Blended CPM by Asset Tier
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.0), dpi=220)
    at_sorted = asset_summary.sort_values("avg_roi_multiple", ascending=True)
    colors_roi = [
        PALETTE["emerald"] if r >= ROI_HIGH_BARGAIN_MIN else (PALETTE["teal"] if r >= ROI_FAIR_MIN else PALETTE["coral"])
        for r in at_sorted["avg_roi_multiple"]
    ]
    bars = ax1.barh(at_sorted["asset_name"], at_sorted["avg_roi_multiple"], color=colors_roi, height=0.58)
    ax1.axvline(1.75, color=PALETTE["navy"], linestyle="--", linewidth=1.2, label="Fair Value Target (1.75x)")
    ax1.set_title("Average ROI Multiple by Asset Tier", color=PALETTE["navy"], pad=12)
    ax1.set_xlabel("EMV / Annual Fee (ROI Multiple)")
    ax1.set_xlim(0, max(at_sorted["avg_roi_multiple"]) * 1.22)
    ax1.legend(loc="lower right", frameon=True, fontsize=8.5)
    for bar, val in zip(bars, at_sorted["avg_roi_multiple"]):
        ax1.text(
            val + 0.06,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f}x",
            va="center",
            fontweight="bold",
            fontsize=9,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0),
        )

    bars2 = ax2.barh(at_sorted["asset_name"], at_sorted["avg_blended_cpm_inr"], color=PALETTE["deep_blue"], height=0.58)
    ax2.set_title("Cross-Platform Blended CPM (INR)", color=PALETTE["navy"], pad=12)
    ax2.set_xlabel("Blended CPM (INR per 1,000 Quality Impressions)")
    ax2.set_xlim(0, max(at_sorted["avg_blended_cpm_inr"]) * 1.22)
    ax2.set_yticklabels([])
    for bar, val in zip(bars2, at_sorted["avg_blended_cpm_inr"]):
        ax2.text(val + 4, bar.get_y() + bar.get_height() / 2, f"₹{val:.0f}", va="center", fontweight="bold", fontsize=9)

    fig.suptitle("Digital Content & Lead Arm Assets Outperform Principal Jersey Front on Efficiency", fontsize=14, fontweight="bold", color=PALETTE["navy"], y=1.02)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "01_roi_by_asset_tier.png", bbox_inches="tight")
    plt.close(fig)

    # 2. Sponsor Value Matrix: Annual Fee vs Total EMV
    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=220)
    verdict_colors = {
        "High-ROI Bargain": PALETTE["emerald"],
        "Fair Market Value": PALETTE["amber"],
        "Overpriced / Under-Leveraged": PALETTE["coral"],
    }
    for verdict, grp in sponsor_summary.groupby("deal_verdict"):
        ax.scatter(
            grp["annual_fee_cr"],
            grp["total_emv_cr"],
            s=grp["purchase_intent_lift_pct"] * 18,
            color=verdict_colors[verdict],
            alpha=0.86,
            edgecolors=PALETTE["navy"],
            linewidth=0.9,
            label=verdict,
        )

    max_x = sponsor_summary["annual_fee_cr"].max() * 1.08
    x_line = np.linspace(0, max_x, 100)
    ax.plot(x_line, x_line * 1.0, linestyle=":", color=PALETTE["slate"], linewidth=1.2, label="1.0x Breakeven")
    ax.plot(x_line, x_line * 2.0, linestyle="--", color=PALETTE["emerald"], linewidth=1.3, label="2.0x High-ROI Threshold")

    # Annotate key performers with explicit non-overlapping offsets & leader lines
    label_offsets = {
        "SP14": (18, 22),    # Ather Energy
        "SP18": (-48, 18),   # PhonePe
        "SP24": (-44, -18),  # Boat Lifestyle
        "SP15": (22, 10),    # Bajaj Finserv
        "SP13": (14, 10),    # Campa Cola
        "SP10": (14, 8),     # My11Circle
        "SP07": (-70, 14),   # Qatar Airways
        "SP04": (-65, -22),  # TVS Eurogrip
        "SP06": (14, -16),   # Etihad Airways
        "SP23": (14, -14),   # Greenply
    }
    for _, r in sponsor_summary[sponsor_summary["sponsor_id"].isin(label_offsets)].iterrows():
        dx, dy = label_offsets[r["sponsor_id"]]
        ax.annotate(
            f"{r['brand_name']} ({r['roi_multiple']:.2f}x)",
            (r["annual_fee_cr"], r["total_emv_cr"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.2,
            fontweight="bold",
            color=PALETTE["navy"],
            arrowprops=dict(arrowstyle="-", color=PALETTE["slate"], lw=0.75, alpha=0.7),
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.8),
        )

    ax.set_title("Sponsorship Fee vs. Delivered EMV (Bubble Size = Purchase Intent Lift %)", color=PALETTE["navy"], pad=12)
    ax.set_xlabel("Annual Sponsorship Fee (INR Crores)")
    ax.set_ylabel("Total Equivalent Media Value — EMV (INR Crores)")
    ax.set_xlim(0, max_x)
    ax.set_ylim(0, sponsor_summary["total_emv_cr"].max() * 1.15)
    ax.legend(loc="upper left", frameon=True, fontsize=8.8)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "02_sponsor_value_matrix.png", bbox_inches="tight")
    plt.close(fig)

    # 3. Platform EMV Breakdown (TV vs OTT vs Social) across Top 12 Sponsors by EMV
    fig, ax = plt.subplots(figsize=(11.0, 5.6), dpi=220)
    top12 = sponsor_summary.sort_values("total_emv_cr", ascending=True).tail(12)
    labels = [f"{r['brand_name']} ({r['franchise_id']})" for _, r in top12.iterrows()]
    ax.barh(labels, top12["tv_emv_cr"], color=PALETTE["navy"], label="Linear TV EMV")
    ax.barh(labels, top12["ott_emv_cr"], left=top12["tv_emv_cr"], color=PALETTE["teal"], label="OTT Digital EMV")
    ax.barh(
        labels,
        top12["social_emv_cr"],
        left=top12["tv_emv_cr"] + top12["ott_emv_cr"],
        color=PALETTE["amber"],
        label="Social Earned EMV",
    )
    for idx, (_, r) in enumerate(top12.iterrows()):
        ax.text(r["total_emv_cr"] + 1.0, idx, f"₹{r['total_emv_cr']:.1f} Cr ({r['roi_multiple']:.2f}x)", va="center", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_title("Cross-Platform EMV Composition — Top 12 Contracts by Total Media Value", color=PALETTE["navy"], pad=12)
    ax.set_xlabel("Equivalent Media Value (INR Crores)")
    ax.set_xlim(0, top12["total_emv_cr"].max() * 1.22)
    ax.legend(loc="lower right", frameon=True)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "03_platform_emv_breakdown.png", bbox_inches="tight")
    plt.close(fig)

    # 4. Franchise Commercial Yield vs Revenue
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=220)
    fr_sorted = franchise_summary.sort_values("emv_to_fee_ratio", ascending=False)
    x = np.arange(len(fr_sorted))
    w = 0.38
    ax.bar(x - w / 2, fr_sorted["total_sponsorship_rev_cr"], width=w, color=PALETTE["slate"], label="Sponsor Fee Paid (INR Cr)")
    ax.bar(x + w / 2, fr_sorted["total_emv_delivered_cr"], width=w, color=PALETTE["teal"], label="Total EMV Delivered (INR Cr)")
    for i, (_, r) in enumerate(fr_sorted.iterrows()):
        tag = "*" if r["made_playoffs"] == 1 else ""
        ax.text(i + w / 2, r["total_emv_delivered_cr"] + 1.8, f"{r['emv_to_fee_ratio']:.2f}x{tag}", ha="center", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_xticks(x)
    ax.set_xticklabels(fr_sorted["franchise_id"], fontweight="bold")
    ax.set_title("Franchise Commercial Value Delivered vs. Fee (* = Playoff Qualifier)", color=PALETTE["navy"], pad=12)
    ax.set_ylabel("INR Crores")
    ax.set_ylim(0, fr_sorted["total_emv_delivered_cr"].max() * 1.18)
    ax.legend(loc="upper right", frameon=True)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "04_franchise_reach_vs_yield.png", bbox_inches="tight")
    plt.close(fig)

    # 5. Playoff Uplift & Digital Bundling Impact
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=220)
    league_vals = enriched_df.loc[enriched_df["is_playoff"] == 0, "total_emv_cr"]
    playoff_vals = enriched_df.loc[enriched_df["is_playoff"] == 1, "total_emv_cr"]
    bp = ax1.boxplot([league_vals, playoff_vals], tick_labels=["League Stage\n(n=70 matches)", "Playoffs\n(n=4 matches)"], patch_artist=True, widths=0.45)
    bp["boxes"][0].set_facecolor("#CBD5E1")
    bp["boxes"][1].set_facecolor(PALETTE["teal"])
    for med in bp["medians"]:
        med.set_color(PALETTE["navy"])
        med.set_linewidth(2)
    uplift = (playoff_vals.mean() / league_vals.mean() - 1) * 100
    ax1.set_title(f"Playoff Match EMV Uplift (+{uplift:.1f}% Mean, p < 0.001)", color=PALETTE["navy"], pad=10)
    ax1.set_ylabel("Single-Match Sponsor EMV (INR Cr)")

    bd_means = sponsor_summary.groupby("is_bundled_digital")[["roi_multiple", "purchase_intent_lift_pct"]].mean()
    cats = ["Unbundled Asset Only", "Bundled w/ Digital Add-On"]
    x2 = np.arange(2)
    bars_bd = ax2.bar(x2, bd_means["roi_multiple"], color=[PALETTE["slate"], PALETTE["emerald"]], width=0.48)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cats, fontweight="bold")
    ax2.set_title("Digital Bundling Drives Higher ROI & Intent Lift", color=PALETTE["navy"], pad=10)
    ax2.set_ylabel("Mean Sponsorship ROI Multiple")
    ax2.set_ylim(0, bd_means["roi_multiple"].max() * 1.28)
    for idx_b, (bar, roi_v, int_v) in enumerate(zip(bars_bd, bd_means["roi_multiple"], bd_means["purchase_intent_lift_pct"])):
        ax2.text(bar.get_x() + bar.get_width() / 2, roi_v + 0.08, f"{roi_v:.2f}x ROI\n({int_v:.1f}% Intent Lift)", ha="center", fontsize=9, fontweight="bold", color=PALETTE["navy"])

    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "05_playoff_uplift_distribution.png", bbox_inches="tight")
    plt.close(fig)

    # 6. Category Saturation vs Brand Recall
    fig, ax = plt.subplots(figsize=(10.0, 5.2), dpi=220)
    cat_df = (
        sponsor_summary.groupby("category", as_index=False)
        .agg(
            sponsor_count=("sponsor_id", "count"),
            total_spend_cr=("annual_fee_cr", "sum"),
            avg_roi=("roi_multiple", "mean"),
            avg_recall=("aided_recall_pct", "mean"),
        )
        .sort_values("avg_recall", ascending=True)
    )
    bars_cat = ax.barh(cat_df["category"], cat_df["avg_recall"], color=PALETTE["deep_blue"], height=0.58)
    ax.set_title("Category Clutter Penalty: Crowded Categories See Lower Average Aided Recall", color=PALETTE["navy"], pad=12)
    ax.set_xlabel("Average Aided Brand Recall (%)")
    ax.set_xlim(0, cat_df["avg_recall"].max() * 1.28)
    for bar, (_, r) in zip(bars_cat, cat_df.iterrows()):
        cnt = int(r["sponsor_count"])
        unit_lbl = "brand" if cnt == 1 else "brands"
        ax.text(
            r["avg_recall"] + 1.0,
            bar.get_y() + bar.get_height() / 2,
            f"{r['avg_recall']:.1f}%  ({cnt} {unit_lbl} | {r['avg_roi']:.2f}x ROI)",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color=PALETTE["navy"],
        )
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "06_category_saturation_vs_brand_lift.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    franchises_df = pd.read_csv(DATA_RAW_DIR / "franchises.csv")
    asset_tiers_df = pd.read_csv(DATA_RAW_DIR / "asset_tiers.csv")
    sponsors_df = pd.read_csv(DATA_RAW_DIR / "sponsors.csv")
    matches_df = pd.read_csv(DATA_RAW_DIR / "matches.csv")
    exposure_df = pd.read_csv(DATA_RAW_DIR / "exposure_logs.csv")
    survey_df = pd.read_csv(DATA_RAW_DIR / "fan_brand_survey.csv")

    enriched_df = compute_match_exposure_metrics(exposure_df, matches_df, asset_tiers_df, sponsors_df, franchises_df)
    sponsor_summary = summarize_sponsors(enriched_df, sponsors_df, asset_tiers_df, franchises_df, survey_df)
    franchise_summary = summarize_franchises(enriched_df, sponsor_summary, franchises_df)
    asset_summary = summarize_asset_tiers(sponsor_summary, asset_tiers_df)
    stats_results = run_statistical_tests(enriched_df, sponsor_summary)

    enriched_df.to_csv(DATA_PROCESSED_DIR / "match_exposure_enriched.csv", index=False)
    sponsor_summary.to_csv(DATA_PROCESSED_DIR / "sponsor_valuation_summary.csv", index=False)
    franchise_summary.to_csv(DATA_PROCESSED_DIR / "franchise_valuation_summary.csv", index=False)
    asset_summary.to_csv(DATA_PROCESSED_DIR / "asset_tier_summary.csv", index=False)
    with open(DATA_PROCESSED_DIR / "statistical_tests.json", "w", encoding="utf-8") as f:
        json.dump(stats_results, f, indent=2)

    generate_charts(sponsor_summary, asset_summary, franchise_summary, enriched_df)

    print("Valuation pipeline complete.")
    print(json.dumps(stats_results, indent=2))


if __name__ == "__main__":
    main()
