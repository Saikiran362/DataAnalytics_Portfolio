-- =============================================================================
-- 01_schema_and_cleaning.sql
-- PulseFlow SaaS Product Funnel, Cohort Retention & Experimentation Warehouse
-- Demonstrates SQL-native deduplication, bot filtering, UTM standardization,
-- session/event ordering with window functions, and analytical mart views.
-- =============================================================================

-- Raw Landing Tables (loaded from data/raw/*.csv)
DROP VIEW IF EXISTS v_experiment_readout;
DROP VIEW IF EXISTS v_cohort_retention;
DROP VIEW IF EXISTS v_user_funnel_mart;
DROP VIEW IF EXISTS v_events_clean;
DROP VIEW IF EXISTS v_users_clean;

-- 1. Staging View: Clean & Deduplicated Users (SQL equivalent of clean_pipeline.py)
CREATE VIEW v_users_clean AS
WITH dedup_users AS (
    SELECT
        user_id,
        email,
        datetime(signup_at) AS signup_at,
        strftime('%Y-%m', signup_at) AS signup_month,
        acquisition_channel_raw,
        device_type,
        company_size,
        country,
        is_internal_flag,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY datetime(signup_at) ASC) AS rn
    FROM raw_users
)
SELECT
    user_id,
    email,
    signup_at,
    signup_month,
    CASE
        WHEN LOWER(TRIM(COALESCE(acquisition_channel_raw, ''))) IN ('organic / seo', 'organic', 'seo_organic', '') THEN 'Organic / SEO'
        WHEN LOWER(TRIM(acquisition_channel_raw)) IN ('product-led viral', 'referral_viral', 'viral_invite') THEN 'Product-Led Viral'
        WHEN LOWER(TRIM(acquisition_channel_raw)) IN ('paid search', 'google_ads', 'paid-search', 'paid_search') THEN 'Paid Search'
        WHEN LOWER(TRIM(acquisition_channel_raw)) IN ('paid social', 'paid_social', 'fb/ig ads', 'linkedin_paid') THEN 'Paid Social'
        WHEN LOWER(TRIM(acquisition_channel_raw)) IN ('outbound sales', 'outbound', 'sdr_outbound') THEN 'Outbound Sales'
        ELSE 'Organic / SEO'
    END AS acquisition_channel,
    device_type,
    company_size,
    country
FROM dedup_users
WHERE rn = 1
  AND COALESCE(is_internal_flag, 0) = 0
  AND user_id NOT LIKE 'USR-QA-%'
  AND LOWER(email) NOT LIKE '%@internal-pulseflow.test'
  AND LOWER(email) NOT LIKE '%@botmail.dev';

-- 2. Staging View: Deduplicated & Validated Events (removes orphans, clock skew, SDK double-fires)
CREATE VIEW v_events_clean AS
WITH joined_events AS (
    SELECT
        e.event_id,
        e.user_id,
        e.session_id,
        e.event_name,
        datetime(e.event_timestamp) AS event_timestamp,
        COALESCE(NULLIF(TRIM(e.device_type), ''), u.device_type) AS device_type,
        e.time_to_complete_sec,
        u.signup_at,
        LAG(datetime(e.event_timestamp)) OVER (
            PARTITION BY e.user_id, e.event_name
            ORDER BY datetime(e.event_timestamp)
        ) AS prev_same_event_ts
    FROM raw_events e
    INNER JOIN v_users_clean u
        ON e.user_id = u.user_id
    WHERE datetime(e.event_timestamp) >= u.signup_at
)
SELECT
    event_id,
    user_id,
    session_id,
    event_name,
    event_timestamp,
    device_type,
    time_to_complete_sec
FROM joined_events
WHERE prev_same_event_ts IS NULL
   OR (julianday(event_timestamp) - julianday(prev_same_event_ts)) * 86400.0 > 10.0;

-- 3. Analytical Mart: User-Level Funnel, Retention & Experiment Facts
--    (Materialized clean tables are also loaded as `users`, `events`, `experiments`, `subscriptions`, `user_funnel_mart`)
CREATE VIEW v_user_funnel_mart AS
SELECT
    m.user_id,
    m.signup_at,
    m.signup_month,
    m.acquisition_channel,
    m.device_type,
    m.company_size,
    m.country,
    m.did_workspace,
    m.did_activate,
    m.activated_14d,
    m.did_invite,
    m.did_convert,
    m.support_ticket_14d,
    m.time_to_activate_hrs,
    m.ret_d1,
    m.ret_d7,
    m.ret_d14,
    m.ret_d30,
    m.ret_d60,
    m.ret_d90,
    m.experiment_id,
    m.variant,
    m.plan_tier,
    m.billing_cycle,
    m.mrr_usd,
    m.arr_usd,
    m.realized_revenue_usd,
    m.is_churned
FROM user_funnel_mart m;
