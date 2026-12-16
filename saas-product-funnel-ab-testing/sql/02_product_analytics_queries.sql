-- =============================================================================
-- 02_product_analytics_queries.sql
-- Interview-Grade Product, Cohort, Experimentation & Unit Economics SQL Queries
-- =============================================================================

-- Q1: Overall 5-Stage PLG Funnel & Step-to-Step Conversion / Drop-Off Rates
WITH funnel_counts AS (
    SELECT
        COUNT(*) AS stage_1_signup,
        SUM(did_workspace) AS stage_2_workspace,
        SUM(did_activate) AS stage_3_activated,
        SUM(did_invite) AS stage_4_aha_invite,
        SUM(did_convert) AS stage_5_paid
    FROM user_funnel_mart
)
SELECT '1. Signup' AS stage, stage_1_signup AS users, 100.0 AS pct_of_signups, 100.0 AS step_conversion_pct FROM funnel_counts
UNION ALL
SELECT '2. Workspace Created', stage_2_workspace, ROUND(100.0 * stage_2_workspace / stage_1_signup, 2), ROUND(100.0 * stage_2_workspace / stage_1_signup, 2) FROM funnel_counts
UNION ALL
SELECT '3. Activated (First Key Action)', stage_3_activated, ROUND(100.0 * stage_3_activated / stage_1_signup, 2), ROUND(100.0 * stage_3_activated / stage_2_workspace, 2) FROM funnel_counts
UNION ALL
SELECT '4. Aha Moment (Team Invite)', stage_4_aha_invite, ROUND(100.0 * stage_4_aha_invite / stage_1_signup, 2), ROUND(100.0 * stage_4_aha_invite / stage_3_activated, 2) FROM funnel_counts
UNION ALL
SELECT '5. Paid Conversion', stage_5_paid, ROUND(100.0 * stage_5_paid / stage_1_signup, 2), ROUND(100.0 * stage_5_paid / stage_4_aha_invite, 2) FROM funnel_counts;

-- Q2: Funnel Breakdown by Acquisition Channel & Device (Pinpointing Activation Bottleneck)
SELECT
    acquisition_channel,
    device_type,
    COUNT(*) AS signups,
    ROUND(100.0 * SUM(did_workspace) / COUNT(*), 2) AS workspace_pct,
    ROUND(100.0 * SUM(did_activate) / COUNT(*), 2) AS activation_pct,
    ROUND(100.0 * SUM(did_invite) / COUNT(*), 2) AS invite_pct,
    ROUND(100.0 * SUM(did_convert) / COUNT(*), 2) AS paid_conv_pct,
    ROUND(AVG(time_to_activate_hrs), 2) AS avg_hrs_to_activate
FROM user_funnel_mart
GROUP BY acquisition_channel, device_type
ORDER BY paid_conv_pct DESC;

-- Q3: Monthly Signup Cohort Retention Matrix (Days 1, 7, 14, 30, 60, 90)
SELECT
    signup_month,
    COUNT(*) AS cohort_size,
    ROUND(100.0 * AVG(ret_d1), 2) AS d1_pct,
    ROUND(100.0 * AVG(ret_d7), 2) AS d7_pct,
    ROUND(100.0 * AVG(ret_d14), 2) AS d14_pct,
    ROUND(100.0 * AVG(ret_d30), 2) AS d30_pct,
    ROUND(100.0 * AVG(ret_d60), 2) AS d60_pct,
    ROUND(100.0 * AVG(ret_d90), 2) AS d90_pct
FROM user_funnel_mart
GROUP BY signup_month
ORDER BY signup_month;

-- Q4: "Aha Moment" Multiplier — Impact of Team Invite on Paid Conversion & D30 Retention
SELECT
    CASE
        WHEN did_activate = 0 THEN '1. Not Activated'
        WHEN did_activate = 1 AND did_invite = 0 THEN '2. Activated Only (No Invite)'
        ELSE '3. Activated + Team Invite (Aha!)'
    END AS activation_segment,
    COUNT(*) AS users,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS user_share_pct,
    ROUND(100.0 * AVG(did_convert), 2) AS paid_conversion_pct,
    ROUND(100.0 * AVG(ret_d30), 2) AS d30_retention_pct,
    ROUND(AVG(CASE WHEN did_convert = 1 THEN mrr_usd END), 2) AS avg_paid_mrr
FROM user_funnel_mart
GROUP BY 1
ORDER BY 1;

-- Q5: A/B Experiment (EXP-2025-04) — Overall vs. Device-Segmented Readout (Simpson's Paradox)
SELECT
    'ALL_DEVICES' AS segment,
    variant,
    COUNT(*) AS assigned_users,
    ROUND(100.0 * AVG(activated_14d), 2) AS activation_14d_pct,
    ROUND(100.0 * AVG(did_convert), 2) AS paid_conv_pct,
    ROUND(100.0 * AVG(support_ticket_14d), 2) AS support_ticket_14d_pct,
    ROUND(AVG(activation_ttc_sec) / 60.0, 2) AS avg_ttc_mins
FROM user_funnel_mart
WHERE experiment_id = 'EXP-2025-04'
GROUP BY variant

UNION ALL

SELECT
    device_type AS segment,
    variant,
    COUNT(*) AS assigned_users,
    ROUND(100.0 * AVG(activated_14d), 2) AS activation_14d_pct,
    ROUND(100.0 * AVG(did_convert), 2) AS paid_conv_pct,
    ROUND(100.0 * AVG(support_ticket_14d), 2) AS support_ticket_14d_pct,
    ROUND(AVG(activation_ttc_sec) / 60.0, 2) AS avg_ttc_mins
FROM user_funnel_mart
WHERE experiment_id = 'EXP-2025-04'
GROUP BY device_type, variant
ORDER BY segment, variant;

-- Q6: Novelty Effect Check — Weekly Desktop Experiment Lift Stability
SELECT
    signup_week,
    SUM(CASE WHEN variant = 'control' THEN 1 ELSE 0 END) AS ctrl_n,
    SUM(CASE WHEN variant = 'treatment' THEN 1 ELSE 0 END) AS treat_n,
    ROUND(100.0 * AVG(CASE WHEN variant = 'control' THEN activated_14d END), 2) AS ctrl_act_pct,
    ROUND(100.0 * AVG(CASE WHEN variant = 'treatment' THEN activated_14d END), 2) AS treat_act_pct,
    ROUND(
        100.0 * (
            AVG(CASE WHEN variant = 'treatment' THEN activated_14d END)
            - AVG(CASE WHEN variant = 'control' THEN activated_14d END)
        ),
        2
    ) AS lift_pp
FROM user_funnel_mart
WHERE experiment_id = 'EXP-2025-04'
  AND device_type = 'Desktop'
GROUP BY signup_week
ORDER BY signup_week;

-- Q7: Channel Unit Economics (CAC, Paid Conv %, Realized Revenue, Blended LTV:CAC)
WITH channel_costs AS (
    SELECT 'Organic / SEO' AS acquisition_channel, 8.50 AS cac_per_signup UNION ALL
    SELECT 'Product-Led Viral', 4.20 UNION ALL
    SELECT 'Paid Search', 28.00 UNION ALL
    SELECT 'Paid Social', 34.00 UNION ALL
    SELECT 'Outbound Sales', 62.00
)
SELECT
    m.acquisition_channel,
    COUNT(*) AS total_signups,
    SUM(m.did_convert) AS paid_customers,
    ROUND(100.0 * SUM(m.did_convert) / COUNT(*), 2) AS paid_conv_pct,
    ROUND(c.cac_per_signup, 2) AS cac_per_signup_usd,
    ROUND(COUNT(*) * c.cac_per_signup, 2) AS total_acq_spend_usd,
    ROUND(SUM(m.realized_revenue_usd), 2) AS total_realized_rev_usd,
    ROUND(SUM(m.mrr_usd * CASE WHEN m.is_churned = 0 THEN 12 ELSE 0 END), 2) AS active_arr_usd,
    ROUND(AVG(CASE WHEN m.did_convert = 1 THEN m.mrr_usd END), 2) AS avg_mrr_usd,
    ROUND(100.0 * AVG(CASE WHEN m.did_convert = 1 THEN m.is_churned END), 2) AS paid_churn_pct,
    ROUND((COUNT(*) * c.cac_per_signup) / NULLIF(SUM(m.did_convert), 0), 2) AS cac_per_paid_customer_usd
FROM user_funnel_mart m
JOIN channel_costs c
  ON m.acquisition_channel = c.acquisition_channel
GROUP BY m.acquisition_channel, c.cac_per_signup
ORDER BY total_realized_rev_usd DESC;
