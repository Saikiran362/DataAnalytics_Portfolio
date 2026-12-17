"""Clean raw Telecom/ISP operational & billing tables and build reconciled marts.

Removes internal NOC test accounts, deduplicates webhook order retries, SNMP alert
bursts, duplicate CRM tickets, and duplicate invoice retry rows, while normalizing
ticket categories and computing subscriber-level root-cause flags.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import DATA_PROCESSED_DIR, DATA_RAW_DIR, PROVISIONING_DELAY_THRESHOLD_HRS, TICKET_HANDLING_COST_USD


CATEGORY_MAP = {
    "billing dispute": "Billing Dispute",
    "billing_dispute": "Billing Dispute",
    "complete outage": "Complete Outage",
    "slow speed / packet loss": "Slow Speed / Packet Loss",
    "slow_speed": "Slow Speed / Packet Loss",
}


def run_cleaning_pipeline() -> dict[str, pd.DataFrame]:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    audit_rows: list[dict] = []

    dim_plans = pd.read_csv(DATA_RAW_DIR / "dim_plans.csv")
    dim_nodes = pd.read_csv(DATA_RAW_DIR / "dim_nodes.csv")

    # ------------------------------------------------------------------
    # 1. Clean Subscribers
    # ------------------------------------------------------------------
    subs_raw = pd.read_csv(DATA_RAW_DIR / "subscribers_raw.csv")
    subs_raw["order_date"] = pd.to_datetime(subs_raw["order_date"])
    subs_raw["activation_date"] = pd.to_datetime(subs_raw["activation_date"])
    subs_raw["billing_start_date"] = pd.to_datetime(subs_raw["billing_start_date"])
    subs_raw["churn_date"] = pd.to_datetime(subs_raw["churn_date"])
    n_s_raw = len(subs_raw)

    subs_dedup = subs_raw.sort_values("order_date").drop_duplicates(subset=["subscriber_id"], keep="first")
    n_s_dups = n_s_raw - len(subs_dedup)

    test_mask = (subs_dedup["is_test_account"] == 1) | subs_dedup["subscriber_id"].str.startswith("SUB-TEST-") | subs_dedup["email"].str.contains("@internal-noc.test", na=False)
    n_s_test = int(test_mask.sum())
    subs_clean = subs_dedup.loc[~test_mask].drop(columns=["is_test_account"]).sort_values("order_date").reset_index(drop=True)
    subs_clean["order_month"] = subs_clean["order_date"].dt.to_period("M").astype(str)
    subs_clean["is_delayed_prov"] = (subs_clean["provisioning_delay_hrs"] > PROVISIONING_DELAY_THRESHOLD_HRS).astype(int)
    subs_clean["has_billing_sync_bug"] = (subs_clean["billing_start_date"] < subs_clean["activation_date"]).astype(int)
    subs_clean["is_churned"] = (subs_clean["status"] == "Churned").astype(int)

    audit_rows.extend([
        {"table": "subscribers", "rule": "Raw subscriber rows", "rows_affected": n_s_raw, "action": "Baseline"},
        {"table": "subscribers", "rule": "Duplicate subscriber_id (order retries)", "rows_affected": n_s_dups, "action": "Dropped"},
        {"table": "subscribers", "rule": "Internal NOC test accounts", "rows_affected": n_s_test, "action": "Filtered out"},
        {"table": "subscribers", "rule": "Final clean subscribers", "rows_affected": len(subs_clean), "action": "Retained"},
    ])

    # ------------------------------------------------------------------
    # 2. Clean Network Incidents (Deduplicate SNMP bursts within 2 mins on same node+cause)
    # ------------------------------------------------------------------
    inc_raw = pd.read_csv(DATA_RAW_DIR / "network_incidents_raw.csv")
    inc_raw["outage_start"] = pd.to_datetime(inc_raw["outage_start"])
    inc_raw["outage_end"] = pd.to_datetime(inc_raw["outage_end"])
    n_i_raw = len(inc_raw)

    inc_sorted = inc_raw.sort_values(["node_id", "root_cause", "outage_start"]).reset_index(drop=True)
    diff_sec = inc_sorted.groupby(["node_id", "root_cause"])["outage_start"].diff().dt.total_seconds()
    snmp_dup_mask = diff_sec.notna() & (diff_sec <= 120.0)
    n_i_dups = int(snmp_dup_mask.sum())
    inc_clean = inc_sorted.loc[~snmp_dup_mask].sort_values("outage_start").reset_index(drop=True)
    inc_clean["incident_month"] = inc_clean["outage_start"].dt.to_period("M").astype(str)

    audit_rows.extend([
        {"table": "network_incidents", "rule": "Raw incident alerts", "rows_affected": n_i_raw, "action": "Baseline"},
        {"table": "network_incidents", "rule": "SNMP duplicate bursts (<=120s)", "rows_affected": n_i_dups, "action": "Deduplicated"},
        {"table": "network_incidents", "rule": "Final clean incidents", "rows_affected": len(inc_clean), "action": "Retained"},
    ])

    # ------------------------------------------------------------------
    # 3. Clean Support Tickets
    # ------------------------------------------------------------------
    tkt_raw = pd.read_csv(DATA_RAW_DIR / "support_tickets_raw.csv")
    tkt_raw["created_at"] = pd.to_datetime(tkt_raw["created_at"])
    tkt_raw["resolved_at"] = pd.to_datetime(tkt_raw["resolved_at"])
    n_t_raw = len(tkt_raw)

    # Filter test/orphan subscribers
    tkt_valid = tkt_raw.merge(subs_clean[["subscriber_id"]], on="subscriber_id", how="inner")
    n_t_test = n_t_raw - len(tkt_valid)

    # Normalize category casing
    tkt_valid["category"] = tkt_valid["category_raw"].astype(str).str.strip().str.lower().map(CATEGORY_MAP).fillna("Other")

    # Deduplicate same subscriber + category within 1 hour
    tkt_valid = tkt_valid.sort_values(["subscriber_id", "category", "created_at"]).reset_index(drop=True)
    t_diff = tkt_valid.groupby(["subscriber_id", "category"])["created_at"].diff().dt.total_seconds()
    tkt_dup_mask = (t_diff.notna() & (t_diff <= 3600.0)) | tkt_valid["ticket_id"].str.startswith("TKT-DUP-")
    n_t_dups = int(tkt_dup_mask.sum())
    tkt_clean = tkt_valid.loc[~tkt_dup_mask].drop(columns=["category_raw"]).sort_values("created_at").reset_index(drop=True)
    tkt_clean["ticket_month"] = tkt_clean["created_at"].dt.to_period("M").astype(str)
    tkt_clean["handling_cost_usd"] = TICKET_HANDLING_COST_USD

    audit_rows.extend([
        {"table": "support_tickets", "rule": "Raw CRM tickets", "rows_affected": n_t_raw, "action": "Baseline"},
        {"table": "support_tickets", "rule": "Test-account / orphan tickets", "rows_affected": n_t_test, "action": "Filtered out"},
        {"table": "support_tickets", "rule": "Duplicate CRM ticket escalations", "rows_affected": n_t_dups, "action": "Deduplicated"},
        {"table": "support_tickets", "rule": "Final clean tickets", "rows_affected": len(tkt_clean), "action": "Retained"},
    ])

    # ------------------------------------------------------------------
    # 4. Clean Billing Ledger
    # ------------------------------------------------------------------
    led_raw = pd.read_csv(DATA_RAW_DIR / "billing_ledger_raw.csv")
    n_l_raw = len(led_raw)

    led_valid = led_raw.merge(subs_clean[["subscriber_id"]], on="subscriber_id", how="inner")
    n_l_test = n_l_raw - len(led_valid)

    # Deduplicate payment-retry rows (keep 1 canonical invoice per subscriber_id + billing_month)
    led_valid = led_valid.sort_values(["subscriber_id", "billing_month", "invoice_id"]).reset_index(drop=True)
    led_dup_mask = led_valid.duplicated(subset=["subscriber_id", "billing_month"], keep="first")
    n_l_dups = int(led_dup_mask.sum())
    led_clean = led_valid.loc[~led_dup_mask].reset_index(drop=True)

    audit_rows.extend([
        {"table": "billing_ledger", "rule": "Raw ledger entries", "rows_affected": n_l_raw, "action": "Baseline"},
        {"table": "billing_ledger", "rule": "Test-account ledger rows", "rows_affected": n_l_test, "action": "Filtered out"},
        {"table": "billing_ledger", "rule": "Duplicate payment-retry invoices", "rows_affected": n_l_dups, "action": "Deduplicated"},
        {"table": "billing_ledger", "rule": "Final clean invoices", "rows_affected": len(led_clean), "action": "Retained"},
    ])

    # ------------------------------------------------------------------
    # 5. Build Subscriber Analytical Mart (Joining Plans, Nodes, Tickets, Billing)
    # ------------------------------------------------------------------
    tkt_agg = (
        tkt_clean.groupby("subscriber_id", as_index=False)
        .agg(
            total_tickets=("ticket_id", "count"),
            billing_dispute_tickets=("category", lambda s: int((s == "Billing Dispute").sum())),
            p1_p2_tickets=("priority", lambda s: int(s.isin(["P1", "P2"]).sum())),
            sla_breach_tickets=("sla_breach_flag", "sum"),
            agent_credits_usd=("agent_credit_issued_usd", "sum"),
            ticket_cost_usd=("handling_cost_usd", "sum"),
        )
    )

    # Detect Repeat P1/P2 Ticket Velocity (2+ P1/P2 tickets within 30 days)
    p12 = tkt_clean[tkt_clean["priority"].isin(["P1", "P2"])].sort_values(["subscriber_id", "created_at"]).copy()
    p12["prev_p12_ts"] = p12.groupby("subscriber_id")["created_at"].shift(1)
    p12["days_since_prev_p12"] = (p12["created_at"] - p12["prev_p12_ts"]).dt.total_seconds() / 86400.0
    repeat_uids = set(p12.loc[p12["days_since_prev_p12"].notna() & (p12["days_since_prev_p12"] <= 30.0), "subscriber_id"])

    bill_agg = (
        led_clean.groupby("subscriber_id", as_index=False)
        .agg(
            months_billed=("billing_month", "count"),
            total_billed_usd=("billed_amount_usd", "sum"),
            total_overcharge_usd=("premature_overcharge_usd", "sum"),
            sla_auto_credits_usd=("sla_auto_credit_usd", "sum"),
            duplicate_credit_leak_usd=("duplicate_credit_leak_usd", "sum"),
            total_credit_notes_usd=("total_credit_note_usd", "sum"),
            net_collected_usd=("net_collected_usd", "sum"),
            disputed_or_written_off_invoices=("payment_status", lambda s: int(s.isin(["Disputed", "Written_Off"]).sum())),
        )
    )

    mart = (
        subs_clean
        .merge(dim_plans[["plan_id", "gross_margin", "target_prov_hrs", "sla_uptime_pct"]], on="plan_id", how="left")
        .merge(dim_nodes[["node_id", "node_name", "hardware_gen", "capacity_util_pct", "is_hotspot_design"]], on="node_id", how="left")
        .merge(tkt_agg, on="subscriber_id", how="left")
        .merge(bill_agg, on="subscriber_id", how="left")
    )

    for col in [
        "total_tickets", "billing_dispute_tickets", "p1_p2_tickets", "sla_breach_tickets",
        "agent_credits_usd", "ticket_cost_usd", "months_billed", "total_billed_usd",
        "total_overcharge_usd", "sla_auto_credits_usd", "duplicate_credit_leak_usd",
        "total_credit_notes_usd", "net_collected_usd", "disputed_or_written_off_invoices",
    ]:
        mart[col] = mart[col].fillna(0)

    mart["repeat_p1p2_30d_flag"] = mart["subscriber_id"].isin(repeat_uids).astype(int)
    mart["annualized_arr_usd"] = np.where(mart["is_churned"] == 0, mart["arpu_usd"] * 12.0, 0.0)
    mart["churned_arr_lost_usd"] = np.where(mart["is_churned"] == 1, mart["arpu_usd"] * 12.0, 0.0)

    audit_df = pd.DataFrame(audit_rows)

    dim_plans.to_csv(DATA_PROCESSED_DIR / "dim_plans.csv", index=False)
    dim_nodes.to_csv(DATA_PROCESSED_DIR / "dim_nodes.csv", index=False)
    subs_clean.to_csv(DATA_PROCESSED_DIR / "subscribers_clean.csv", index=False)
    inc_clean.to_csv(DATA_PROCESSED_DIR / "network_incidents_clean.csv", index=False)
    tkt_clean.to_csv(DATA_PROCESSED_DIR / "support_tickets_clean.csv", index=False)
    led_clean.to_csv(DATA_PROCESSED_DIR / "billing_ledger_clean.csv", index=False)
    mart.to_csv(DATA_PROCESSED_DIR / "subscriber_ops_mart.csv", index=False)
    audit_df.to_csv(DATA_PROCESSED_DIR / "data_quality_audit.csv", index=False)

    print("Telecom cleaning pipeline complete:")
    print(audit_df.to_string(index=False))
    return {
        "dim_plans": dim_plans,
        "dim_nodes": dim_nodes,
        "subscribers_clean": subs_clean,
        "incidents_clean": inc_clean,
        "tickets_clean": tkt_clean,
        "ledger_clean": led_clean,
        "subscriber_ops_mart": mart,
        "audit": audit_df,
    }


if __name__ == "__main__":
    run_cleaning_pipeline()
