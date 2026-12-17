-- =============================================================================
-- 01_schema_and_cleaning.sql
-- Telecom / ISP Billing Leakage, Network SLA & Churn Root-Cause Warehouse
-- SQL-native deduplication views using ROW_NUMBER() and LAG() window functions.
-- =============================================================================

DROP VIEW IF EXISTS v_billing_clean;
DROP VIEW IF EXISTS v_tickets_clean;
DROP VIEW IF EXISTS v_incidents_clean;
DROP VIEW IF EXISTS v_subscribers_clean;

-- 1. Staging View: Deduplicated Subscribers (drops order webhook retries & NOC test accounts)
CREATE VIEW v_subscribers_clean AS
WITH ranked_subs AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY subscriber_id
            ORDER BY datetime(order_date) ASC
        ) AS rn
    FROM raw_subscribers
)
SELECT
    subscriber_id,
    email,
    plan_id,
    plan_name,
    segment,
    node_id,
    circle,
    arpu_usd,
    datetime(order_date) AS order_date,
    datetime(activation_date) AS activation_date,
    datetime(billing_start_date) AS billing_start_date,
    provisioning_delay_hrs,
    status,
    churn_date,
    churn_reason
FROM ranked_subs
WHERE rn = 1
  AND COALESCE(is_test_account, 0) = 0
  AND subscriber_id NOT LIKE 'SUB-TEST-%'
  AND LOWER(email) NOT LIKE '%@internal-noc.test';

-- 2. Staging View: Deduplicated Network Incidents (drops SNMP duplicate bursts <= 120s)
CREATE VIEW v_incidents_clean AS
WITH ordered_inc AS (
    SELECT
        *,
        LAG(datetime(outage_start)) OVER (
            PARTITION BY node_id, root_cause
            ORDER BY datetime(outage_start) ASC
        ) AS prev_outage_ts
    FROM raw_network_incidents
)
SELECT
    incident_id,
    node_id,
    circle,
    severity,
    root_cause,
    datetime(outage_start) AS outage_start,
    datetime(outage_end) AS outage_end,
    downtime_mins,
    sla_breached_flag
FROM ordered_inc
WHERE prev_outage_ts IS NULL
   OR (julianday(datetime(outage_start)) - julianday(prev_outage_ts)) * 86400.0 > 120.0;

-- 3. Staging View: Deduplicated & Normalized CRM Support Tickets
CREATE VIEW v_tickets_clean AS
WITH normalized AS (
    SELECT
        t.ticket_id,
        t.subscriber_id,
        t.node_id,
        datetime(t.created_at) AS created_at,
        datetime(t.resolved_at) AS resolved_at,
        CASE
            WHEN LOWER(TRIM(t.category_raw)) IN ('billing dispute', 'billing_dispute') THEN 'Billing Dispute'
            WHEN LOWER(TRIM(t.category_raw)) = 'complete outage' THEN 'Complete Outage'
            WHEN LOWER(TRIM(t.category_raw)) IN ('slow speed / packet loss', 'slow_speed') THEN 'Slow Speed / Packet Loss'
            ELSE 'Other'
        END AS category,
        t.priority,
        t.resolution_hrs,
        t.sla_breach_flag,
        t.agent_credit_issued_usd
    FROM raw_support_tickets t
    INNER JOIN v_subscribers_clean s
        ON t.subscriber_id = s.subscriber_id
),
dedup_tkt AS (
    SELECT
        *,
        LAG(created_at) OVER (
            PARTITION BY subscriber_id, category
            ORDER BY created_at ASC
        ) AS prev_tkt_ts
    FROM normalized
)
SELECT
    ticket_id,
    subscriber_id,
    node_id,
    created_at,
    resolved_at,
    category,
    priority,
    resolution_hrs,
    sla_breach_flag,
    agent_credit_issued_usd
FROM dedup_tkt
WHERE ticket_id NOT LIKE 'TKT-DUP-%'
  AND (prev_tkt_ts IS NULL OR (julianday(created_at) - julianday(prev_tkt_ts)) * 86400.0 > 3600.0);

-- 4. Staging View: Deduplicated Monthly Billing Ledger (removes payment-retry duplicate rows)
CREATE VIEW v_billing_clean AS
WITH ranked_inv AS (
    SELECT
        b.*,
        ROW_NUMBER() OVER (
            PARTITION BY b.subscriber_id, b.billing_month
            ORDER BY b.invoice_id ASC
        ) AS rn
    FROM raw_billing_ledger b
    INNER JOIN v_subscribers_clean s
        ON b.subscriber_id = s.subscriber_id
)
SELECT
    invoice_id,
    subscriber_id,
    billing_month,
    billed_amount_usd,
    premature_overcharge_usd,
    sla_auto_credit_usd,
    duplicate_credit_leak_usd,
    total_credit_note_usd,
    net_collected_usd,
    payment_status
FROM ranked_inv
WHERE rn = 1;
