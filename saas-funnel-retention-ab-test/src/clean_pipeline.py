"""Data cleaning, deduplication, bot-filtering, and funnel mart builder.

Reads messy raw CSVs from data/raw/, applies deterministic quality rules, logs
an auditable Data Quality Report, and writes reconciled clean tables + user mart
to data/processed/.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import DATA_PROCESSED_DIR, DATA_RAW_DIR, OBS_END_DATE


CHANNEL_MAP = {
    "organic / seo": "Organic / SEO",
    "organic": "Organic / SEO",
    "seo_organic": "Organic / SEO",
    "product-led viral": "Product-Led Viral",
    "referral_viral": "Product-Led Viral",
    "viral_invite": "Product-Led Viral",
    "paid search": "Paid Search",
    "google_ads": "Paid Search",
    "paid-search": "Paid Search",
    "paid_search": "Paid Search",
    "paid social": "Paid Social",
    "paid_social": "Paid Social",
    "fb/ig ads": "Paid Social",
    "linkedin_paid": "Paid Social",
    "outbound sales": "Outbound Sales",
    "outbound": "Outbound Sales",
    "sdr_outbound": "Outbound Sales",
}


def _standardize_channel(val: object) -> str:
    if pd.isna(val):
        return "Organic / SEO"
    key = str(val).strip().lower()
    return CHANNEL_MAP.get(key, "Organic / SEO")


def run_cleaning_pipeline() -> dict[str, pd.DataFrame]:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    audit_rows: list[dict] = []

    # ------------------------------------------------------------------
    # 1. Clean Users
    # ------------------------------------------------------------------
    users_raw = pd.read_csv(DATA_RAW_DIR / "users_raw.csv")
    users_raw["signup_at"] = pd.to_datetime(users_raw["signup_at"])
    n_u_raw = len(users_raw)

    # Rule 1a: Deduplicate webhook retry user rows (keep earliest signup_at)
    users_dedup = users_raw.sort_values("signup_at").drop_duplicates(subset=["user_id"], keep="first")
    n_u_dups = n_u_raw - len(users_dedup)

    # Rule 1b: Remove internal QA / bot / loadtest accounts
    bot_email_mask = users_dedup["email"].str.contains(
        r"@internal-pulseflow\.test|@botmail\.dev|^qa_bot_|^loadtest\+",
        case=False,
        na=False,
        regex=True,
    )
    bot_id_mask = users_dedup["user_id"].str.startswith("USR-QA-")
    internal_mask = (users_dedup["is_internal_flag"] == 1) | bot_email_mask | bot_id_mask
    users_clean = users_dedup.loc[~internal_mask].copy()
    n_u_bots = int(internal_mask.sum())

    # Rule 1c: Standardize messy acquisition channel strings & nulls
    n_u_null_ch = int(users_clean["acquisition_channel_raw"].isna().sum())
    users_clean["acquisition_channel"] = users_clean["acquisition_channel_raw"].apply(_standardize_channel)
    users_clean["signup_month"] = users_clean["signup_at"].dt.to_period("M").astype(str)
    users_clean["signup_week"] = users_clean["signup_at"].dt.to_period("W").apply(lambda p: str(p.start_time.date()))
    users_clean = users_clean[
        [
            "user_id",
            "email",
            "signup_at",
            "signup_month",
            "signup_week",
            "acquisition_channel",
            "device_type",
            "company_size",
            "country",
        ]
    ].sort_values("signup_at").reset_index(drop=True)

    audit_rows.extend(
        [
            {"table": "users", "rule": "Raw rows ingested", "rows_affected": n_u_raw, "action": "Baseline"},
            {"table": "users", "rule": "Duplicate user_id (webhook retries)", "rows_affected": n_u_dups, "action": "Dropped"},
            {"table": "users", "rule": "Internal QA / bot accounts", "rows_affected": n_u_bots, "action": "Filtered out"},
            {"table": "users", "rule": "Missing/unstandardized UTM channels", "rows_affected": n_u_null_ch, "action": "Normalized"},
            {"table": "users", "rule": "Final clean users", "rows_affected": len(users_clean), "action": "Retained"},
        ]
    )

    # ------------------------------------------------------------------
    # 2. Clean Events
    # ------------------------------------------------------------------
    events_raw = pd.read_csv(DATA_RAW_DIR / "events_raw.csv")
    events_raw["event_timestamp"] = pd.to_datetime(events_raw["event_timestamp"])
    n_e_raw = len(events_raw)

    # Rule 2a: Inner-join to clean users (drops unlinked orphans + QA bot events)
    events_joined = events_raw.merge(
        users_clean[["user_id", "signup_at", "device_type"]].rename(columns={"device_type": "user_device"}),
        on="user_id",
        how="inner",
    )
    n_e_orphan_bot = n_e_raw - len(events_joined)

    # Rule 2b: Drop pre-signup clock-skew artifacts
    pre_signup_mask = events_joined["event_timestamp"] < events_joined["signup_at"]
    n_e_presignup = int(pre_signup_mask.sum())
    events_valid = events_joined.loc[~pre_signup_mask].copy()

    # Rule 2c: Deduplicate SDK double-fire clicks (same user_id + event_name within 10 seconds)
    events_valid = events_valid.sort_values(["user_id", "event_name", "event_timestamp"]).reset_index(drop=True)
    time_diff = events_valid.groupby(["user_id", "event_name"])["event_timestamp"].diff().dt.total_seconds()
    double_fire_mask = time_diff.notna() & (time_diff <= 10.0)
    n_e_double = int(double_fire_mask.sum())
    events_clean = events_valid.loc[~double_fire_mask].copy()

    # Rule 2d: Backfill missing device_type from user profile
    n_e_null_dev = int(events_clean["device_type"].isna().sum())
    events_clean["device_type"] = events_clean["device_type"].fillna(events_clean["user_device"])
    events_clean = events_clean[
        [
            "event_id",
            "user_id",
            "session_id",
            "event_name",
            "event_timestamp",
            "device_type",
            "time_to_complete_sec",
        ]
    ].sort_values("event_timestamp").reset_index(drop=True)

    audit_rows.extend(
        [
            {"table": "events", "rule": "Raw events ingested", "rows_affected": n_e_raw, "action": "Baseline"},
            {"table": "events", "rule": "Orphan / bot user events", "rows_affected": n_e_orphan_bot, "action": "Filtered out"},
            {"table": "events", "rule": "Pre-signup clock-skew events", "rows_affected": n_e_presignup, "action": "Filtered out"},
            {"table": "events", "rule": "SDK double-fire duplicates (<=10s)", "rows_affected": n_e_double, "action": "Deduplicated"},
            {"table": "events", "rule": "Null event device_type backfilled", "rows_affected": n_e_null_dev, "action": "Imputed"},
            {"table": "events", "rule": "Final clean events", "rows_affected": len(events_clean), "action": "Retained"},
        ]
    )

    # ------------------------------------------------------------------
    # 3. Clean Experiments
    # ------------------------------------------------------------------
    exp_raw = pd.read_csv(DATA_RAW_DIR / "experiments_raw.csv")
    exp_raw["assigned_at"] = pd.to_datetime(exp_raw["assigned_at"])
    n_x_raw = len(exp_raw)

    exp_clean = exp_raw.merge(users_clean[["user_id"]], on="user_id", how="inner")
    exp_clean = exp_clean.sort_values("assigned_at").drop_duplicates(subset=["experiment_id", "user_id"], keep="first")
    n_x_dropped = n_x_raw - len(exp_clean)
    exp_clean = exp_clean.sort_values("assigned_at").reset_index(drop=True)

    audit_rows.extend(
        [
            {"table": "experiments", "rule": "Raw assignments ingested", "rows_affected": n_x_raw, "action": "Baseline"},
            {"table": "experiments", "rule": "QA/bot or duplicate assignments", "rows_affected": n_x_dropped, "action": "Filtered out"},
            {"table": "experiments", "rule": "Final clean assignments", "rows_affected": len(exp_clean), "action": "Retained"},
        ]
    )

    # ------------------------------------------------------------------
    # 4. Clean Subscriptions & Compute Realized Revenue
    # ------------------------------------------------------------------
    subs_raw = pd.read_csv(DATA_RAW_DIR / "subscriptions_raw.csv")
    subs_raw["started_at"] = pd.to_datetime(subs_raw["started_at"])
    subs_raw["churned_at"] = pd.to_datetime(subs_raw["churned_at"])
    n_s_raw = len(subs_raw)

    bad_sub_mask = (subs_raw["mrr_usd"] <= 0) | (subs_raw["status"] == "refunded")
    n_s_bad = int(bad_sub_mask.sum())
    subs_clean = subs_raw.loc[~bad_sub_mask].merge(users_clean[["user_id"]], on="user_id", how="inner").copy()
    subs_clean = subs_clean.sort_values("started_at").drop_duplicates(subset=["user_id"], keep="first").reset_index(drop=True)

    obs_end_ts = pd.Timestamp(OBS_END_DATE) + pd.Timedelta(hours=23, minutes=59, seconds=59)
    effective_end = subs_clean["churned_at"].fillna(obs_end_ts)
    days_active = np.maximum(1.0, (effective_end - subs_clean["started_at"]).dt.total_seconds() / 86400.0)
    subs_clean["months_active"] = np.round(days_active / 30.0, 2)
    subs_clean["realized_revenue_usd"] = np.round(subs_clean["mrr_usd"] * np.maximum(1.0, subs_clean["months_active"]), 2)
    subs_clean["arr_usd"] = subs_clean["mrr_usd"] * 12.0

    audit_rows.extend(
        [
            {"table": "subscriptions", "rule": "Raw billing rows ingested", "rows_affected": n_s_raw, "action": "Baseline"},
            {"table": "subscriptions", "rule": "Negative MRR / refunded ledger anomalies", "rows_affected": n_s_bad, "action": "Excluded"},
            {"table": "subscriptions", "rule": "Final clean subscriptions", "rows_affected": len(subs_clean), "action": "Retained"},
        ]
    )

    # ------------------------------------------------------------------
    # 5. Build Canonical User-Level Funnel & Retention Mart
    # ------------------------------------------------------------------
    mart = users_clean.copy()

    # First occurrence timestamps of funnel events per user
    funnel_events = ["workspace_created", "first_key_action", "team_invite_sent", "trial_converted", "support_ticket_opened"]
    ev_sub = events_clean[events_clean["event_name"].isin(funnel_events)]
    first_ev = (
        ev_sub.sort_values("event_timestamp")
        .groupby(["user_id", "event_name"])["event_timestamp"]
        .first()
        .unstack()
        .reset_index()
    )
    mart = mart.merge(first_ev, on="user_id", how="left")

    # Also capture time_to_complete_sec for first_key_action
    act_ttc = (
        events_clean[events_clean["event_name"] == "first_key_action"]
        .sort_values("event_timestamp")
        .groupby("user_id")["time_to_complete_sec"]
        .first()
        .rename("activation_ttc_sec")
        .reset_index()
    )
    mart = mart.merge(act_ttc, on="user_id", how="left")

    mart["did_workspace"] = mart["workspace_created"].notna().astype(int)
    mart["did_activate"] = mart["first_key_action"].notna().astype(int)
    mart["did_invite"] = mart["team_invite_sent"].notna().astype(int)
    mart["did_convert"] = mart["trial_converted"].notna().astype(int)
    mart["opened_support_ticket"] = mart["support_ticket_opened"].notna().astype(int)

    # 14-day activation flag (critical for unbiased A/B test window)
    act_hours = (mart["first_key_action"] - mart["signup_at"]).dt.total_seconds() / 3600.0
    mart["time_to_activate_hrs"] = np.round(act_hours, 2)
    mart["activated_14d"] = ((mart["did_activate"] == 1) & (act_hours <= 14 * 24)).astype(int)

    # Support ticket within 14 days
    sup_hours = (mart["support_ticket_opened"] - mart["signup_at"]).dt.total_seconds() / 3600.0
    mart["support_ticket_14d"] = ((mart["opened_support_ticket"] == 1) & (sup_hours <= 14 * 24)).astype(int)

    # Retention checkpoints (based on active_session / conversion activity >= day N)
    # Using exact checkpoint flags for Day 1, 7, 14, 30, 60, 90 where user has matured past Day N
    active_ev = events_clean.merge(users_clean[["user_id", "signup_at"]], on="user_id", how="left")
    active_ev["days_since_signup"] = (active_ev["event_timestamp"] - active_ev["signup_at"]).dt.days

    max_obs_days = (obs_end_ts - mart["signup_at"]).dt.days
    for d in [1, 7, 14, 30, 60, 90]:
        # User retained at checkpoint Day d if they had any event in [d, d+3] window (or >= d for exact ping)
        retained_uids = set(
            active_ev.loc[
                (active_ev["event_name"] == "active_session") & (active_ev["days_since_signup"] == d),
                "user_id",
            ]
        )
        matured = max_obs_days >= d
        col = f"ret_d{d}"
        mart[col] = np.where(~matured, np.nan, np.where(mart["user_id"].isin(retained_uids), 1.0, 0.0))

    # Merge Experiment Assignment
    mart = mart.merge(exp_clean[["user_id", "experiment_id", "variant", "assigned_at"]], on="user_id", how="left")

    # Merge Subscription Details
    mart = mart.merge(
        subs_clean[["user_id", "plan_tier", "billing_cycle", "mrr_usd", "arr_usd", "status", "months_active", "realized_revenue_usd"]],
        on="user_id",
        how="left",
    )
    mart["mrr_usd"] = mart["mrr_usd"].fillna(0.0)
    mart["arr_usd"] = mart["arr_usd"].fillna(0.0)
    mart["realized_revenue_usd"] = mart["realized_revenue_usd"].fillna(0.0)
    mart["is_churned"] = np.where(mart["status"] == "churned", 1, 0)

    audit_df = pd.DataFrame(audit_rows)

    # Write processed outputs
    users_clean.to_csv(DATA_PROCESSED_DIR / "users_clean.csv", index=False)
    events_clean.to_csv(DATA_PROCESSED_DIR / "events_clean.csv", index=False)
    exp_clean.to_csv(DATA_PROCESSED_DIR / "experiments_clean.csv", index=False)
    subs_clean.to_csv(DATA_PROCESSED_DIR / "subscriptions_clean.csv", index=False)
    mart.to_csv(DATA_PROCESSED_DIR / "user_funnel_mart.csv", index=False)
    audit_df.to_csv(DATA_PROCESSED_DIR / "data_quality_audit.csv", index=False)

    print("Cleaning pipeline complete:")
    print(audit_df.to_string(index=False))

    return {
        "users_clean": users_clean,
        "events_clean": events_clean,
        "experiments_clean": exp_clean,
        "subscriptions_clean": subs_clean,
        "user_funnel_mart": mart,
        "data_quality_audit": audit_df,
    }


if __name__ == "__main__":
    run_cleaning_pipeline()
