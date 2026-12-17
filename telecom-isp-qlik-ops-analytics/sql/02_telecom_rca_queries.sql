-- =============================================================================
-- 02_telecom_rca_queries.sql
-- Complex SQL Portfolio Suite: Multi-Table Joins, RANK(), DENSE_RANK(),
-- ROW_NUMBER(), LAG(), Rolling Windows & Financial/Operational Root Cause
-- =============================================================================

-- Q1: 6-Table Circle Financial & Operational Scorecard (Complex Multi-Table Join)
WITH inc_by_circle AS (
    SELECT
        circle,
        COUNT(*) AS total_incidents,
        SUM(sla_breached_flag) AS sla_breaches,
        ROUND(SUM(downtime_mins) / 60.0, 1) AS total_downtime_hrs
    FROM network_incidents
    GROUP BY circle
),
tkt_by_sub AS (
    SELECT
        subscriber_id,
        COUNT(*) AS ticket_cnt,
        SUM(handling_cost_usd) AS tkt_cost_usd
    FROM support_tickets
    GROUP BY subscriber_id
),
bill_by_sub AS (
    SELECT
        subscriber_id,
        SUM(net_collected_usd) AS collected_usd,
        SUM(duplicate_credit_leak_usd) AS dup_credit_leak_usd,
        SUM(premature_overcharge_usd) AS overcharge_usd
    FROM billing_ledger
    GROUP BY subscriber_id
)
SELECT
    s.circle,
    COUNT(DISTINCT s.subscriber_id) AS subscribers,
    ROUND(100.0 * AVG(s.is_churned), 2) AS churn_pct,
    ROUND(100.0 * AVG(s.is_delayed_prov), 2) AS delayed_prov_pct,
    ROUND(SUM(b.collected_usd), 2) AS net_collected_usd,
    ROUND(SUM(b.dup_credit_leak_usd), 2) AS duplicate_credit_leak_usd,
    ROUND(SUM(COALESCE(t.tkt_cost_usd, 0)), 2) AS support_cost_usd,
    i.total_incidents,
    i.sla_breaches,
    i.total_downtime_hrs
FROM subscribers s
INNER JOIN dim_plans p ON s.plan_id = p.plan_id
INNER JOIN dim_nodes n ON s.node_id = n.node_id
LEFT JOIN tkt_by_sub t ON s.subscriber_id = t.subscriber_id
LEFT JOIN bill_by_sub b ON s.subscriber_id = b.subscriber_id
LEFT JOIN inc_by_circle i ON s.circle = i.circle
GROUP BY s.circle, i.total_incidents, i.sla_breaches, i.total_downtime_hrs
ORDER BY churn_pct DESC;

-- Q2: Root Cause #1 — Provisioning-to-Billing Sync Defect (>72h Delays Drive Disputes & Churn)
SELECT
    CASE
        WHEN provisioning_delay_hrs <= 48 THEN '1. On-Time (<=48h)'
        WHEN provisioning_delay_hrs <= 72 THEN '2. Moderate (49-72h)'
        ELSE '3. Delayed (>72h)'
    END AS provisioning_bucket,
    COUNT(*) AS subscribers,
    ROUND(100.0 * AVG(has_billing_sync_bug), 2) AS premature_billing_bug_pct,
    ROUND(100.0 * AVG(CASE WHEN billing_dispute_tickets > 0 THEN 1.0 ELSE 0.0 END), 2) AS billing_dispute_pct,
    ROUND(AVG(total_overcharge_usd), 2) AS avg_overcharge_usd,
    ROUND(100.0 * AVG(is_churned), 2) AS churn_pct,
    ROUND(SUM(churned_arr_lost_usd), 2) AS churned_arr_lost_usd
FROM subscriber_ops_mart
GROUP BY 1
ORDER BY 1;

-- Q3: Root Cause #2 — Worst Fiber OLT Nodes Ranked Globally & Within Circle (RANK / DENSE_RANK)
WITH node_perf AS (
    SELECT
        n.node_id,
        n.node_name,
        n.circle,
        n.hardware_gen,
        n.capacity_util_pct,
        COUNT(DISTINCT i.incident_id) AS incidents,
        SUM(i.sla_breached_flag) AS sla_breaches,
        ROUND(SUM(i.downtime_mins) / 60.0, 1) AS downtime_hrs
    FROM dim_nodes n
    LEFT JOIN network_incidents i ON n.node_id = i.node_id
    GROUP BY n.node_id, n.node_name, n.circle, n.hardware_gen, n.capacity_util_pct
),
node_credits AS (
    SELECT
        s.node_id,
        COUNT(DISTINCT s.subscriber_id) AS subscribers,
        ROUND(SUM(m.duplicate_credit_leak_usd + m.sla_auto_credits_usd), 2) AS total_credits_usd,
        ROUND(100.0 * AVG(m.is_churned), 2) AS churn_pct
    FROM subscriber_ops_mart m
    JOIN subscribers s ON m.subscriber_id = s.subscriber_id
    GROUP BY s.node_id
)
SELECT
    p.node_id,
    p.node_name,
    p.circle,
    p.hardware_gen,
    p.capacity_util_pct,
    p.incidents,
    p.sla_breaches,
    p.downtime_hrs,
    c.subscribers,
    c.total_credits_usd,
    c.churn_pct,
    RANK() OVER (ORDER BY p.downtime_hrs DESC) AS global_downtime_rank,
    DENSE_RANK() OVER (PARTITION BY p.circle ORDER BY p.downtime_hrs DESC) AS circle_rank
FROM node_perf p
JOIN node_credits c ON p.node_id = c.node_id
ORDER BY global_downtime_rank ASC
LIMIT 15;

-- Q4: Duplicate Credit-Note Leakage Audit (CRM Agent Credits vs. Billing Auto-Credits in Same Month)
WITH crm_monthly_credits AS (
    SELECT
        subscriber_id,
        strftime('%Y-%m', created_at) AS credit_month,
        SUM(agent_credit_issued_usd) AS crm_agent_credit_usd
    FROM support_tickets
    WHERE agent_credit_issued_usd > 0
    GROUP BY subscriber_id, strftime('%Y-%m', created_at)
)
SELECT
    s.circle,
    s.segment,
    COUNT(*) AS overlapping_leak_events,
    ROUND(SUM(b.sla_auto_credit_usd), 2) AS billing_auto_credit_usd,
    ROUND(SUM(b.duplicate_credit_leak_usd), 2) AS duplicate_leak_usd,
    ROUND(SUM(COALESCE(c.crm_agent_credit_usd, 0)), 2) AS crm_agent_credit_usd
FROM billing_ledger b
JOIN subscribers s ON b.subscriber_id = s.subscriber_id
LEFT JOIN crm_monthly_credits c
    ON b.subscriber_id = c.subscriber_id
   AND b.billing_month = c.credit_month
WHERE b.duplicate_credit_leak_usd > 0
GROUP BY s.circle, s.segment
ORDER BY duplicate_leak_usd DESC;

-- Q5: Root Cause #3 — Repeat P1/P2 Ticket Velocity (LAG Window Function -> 30-Day Rolling Flag)
WITH p12_ordered AS (
    SELECT
        subscriber_id,
        ticket_id,
        created_at,
        LAG(created_at) OVER (
            PARTITION BY subscriber_id
            ORDER BY created_at ASC
        ) AS prev_p12_ts
    FROM support_tickets
    WHERE priority IN ('P1', 'P2')
),
repeat_flagged AS (
    SELECT DISTINCT subscriber_id
    FROM p12_ordered
    WHERE prev_p12_ts IS NOT NULL
      AND (julianday(created_at) - julianday(prev_p12_ts)) <= 30.0
)
SELECT
    CASE
        WHEN r.subscriber_id IS NOT NULL THEN 'Repeat P1/P2 (<=30d)'
        ELSE 'Single / No P1-P2 Burst'
    END AS ticket_velocity_group,
    COUNT(*) AS subscribers,
    ROUND(100.0 * AVG(m.is_churned), 2) AS churn_pct,
    ROUND(AVG(m.arpu_usd), 2) AS avg_arpu_usd,
    ROUND(SUM(m.churned_arr_lost_usd), 2) AS churned_arr_lost_usd
FROM subscriber_ops_mart m
LEFT JOIN repeat_flagged r ON m.subscriber_id = r.subscriber_id
GROUP BY 1
ORDER BY churn_pct DESC;

-- Q6: Latest Support Ticket Immediately Preceding Subscriber Churn (ROW_NUMBER DESC)
WITH pre_churn_tickets AS (
    SELECT
        s.subscriber_id,
        s.segment,
        s.churn_reason,
        t.ticket_id,
        t.category,
        t.priority,
        t.resolution_hrs,
        t.sla_breach_flag,
        ROW_NUMBER() OVER (
            PARTITION BY s.subscriber_id
            ORDER BY datetime(t.created_at) DESC
        ) AS recency_rn
    FROM subscribers s
    INNER JOIN support_tickets t
        ON s.subscriber_id = t.subscriber_id
       AND datetime(t.created_at) <= datetime(s.churn_date)
    WHERE s.is_churned = 1
)
SELECT
    category AS last_ticket_category,
    priority,
    COUNT(*) AS churned_accounts,
    ROUND(AVG(resolution_hrs), 1) AS avg_resolution_hrs,
    ROUND(100.0 * AVG(sla_breach_flag), 2) AS sla_breach_pct
FROM pre_churn_tickets
WHERE recency_rn = 1
GROUP BY category, priority
ORDER BY churned_accounts DESC;

-- Q7: Plan Tier Revenue Assurance & Churned ARR Waterfall (Window SUM Share)
SELECT
    plan_name,
    segment,
    COUNT(*) AS subscribers,
    SUM(is_churned) AS churned_accounts,
    ROUND(100.0 * AVG(is_churned), 2) AS churn_pct,
    ROUND(SUM(net_collected_usd), 2) AS net_collected_usd,
    ROUND(SUM(total_overcharge_usd + duplicate_credit_leak_usd), 2) AS billing_anomaly_usd,
    ROUND(SUM(churned_arr_lost_usd), 2) AS churned_arr_lost_usd,
    ROUND(100.0 * SUM(churned_arr_lost_usd) / SUM(SUM(churned_arr_lost_usd)) OVER (), 2) AS pct_of_total_churned_arr
FROM subscriber_ops_mart
GROUP BY plan_name, segment
ORDER BY churned_arr_lost_usd DESC;

-- Q8: Monthly Billing & Credit Leakage Trend with MoM Delta (LAG)
WITH monthly_fin AS (
    SELECT
        billing_month,
        COUNT(*) AS invoices,
        ROUND(SUM(billed_amount_usd), 2) AS gross_billed_usd,
        ROUND(SUM(total_credit_note_usd), 2) AS total_credits_usd,
        ROUND(SUM(duplicate_credit_leak_usd), 2) AS duplicate_leak_usd,
        ROUND(SUM(net_collected_usd), 2) AS net_collected_usd
    FROM billing_ledger
    GROUP BY billing_month
)
SELECT
    billing_month,
    invoices,
    gross_billed_usd,
    total_credits_usd,
    duplicate_leak_usd,
    net_collected_usd,
    ROUND(net_collected_usd - LAG(net_collected_usd) OVER (ORDER BY billing_month), 2) AS mom_net_collected_delta_usd
FROM monthly_fin
ORDER BY billing_month;
