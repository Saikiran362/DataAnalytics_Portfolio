# Project Documentation — Telecom / ISP Billing Leakage, Network SLA & Churn Root-Cause Analytics

> **Target Role Alignment:** Business, Financial & Operations Systems Analyst (Telecom / ISP) — End-to-End Systems Requirements, Root-Cause Analysis, Business Case ROI, Complex SQL (`JOIN`, `RANK`, `ROW_NUMBER`, `LAG`), and QlikView / Qlik Sense Associative BI.

---

## 1. Executive Charter & Business Problem

A regional fiber broadband & enterprise connectivity ISP (`12,000` active/churned subscribers across `6` Telecom Circles and `48` Fiber OLT Nodes) experienced rising customer churn (`9.61%` over 6 months, **`$1,185,084` churned ARR lost**), elevated billing disputes, and unbudgeted SLA credit payouts.

Because **Order Management (OMS)**, **Network Operations (SNMP)**, **CRM Support**, and **Billing/Collections** operated as disconnected systems, leadership lacked a single source of truth linking operational defects to financial leakage.

### Objectives
1. **Unify & Clean Telemetry:** Reconcile 4 messy operational feeds (`subscribers`, `network_incidents`, `support_tickets`, `billing_ledger`) into a single SQLite analytical warehouse and Qlik Associative Star Schema.
2. **Diagnose Probable Root Causes:** Quantify exact systems/process failures using complex SQL (`JOIN`, `RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`) and statistical hypothesis testing (`scipy.stats`).
3. **Build a Quantified Business Case:** Estimate 1-time CapEx, ongoing OpEx, Net Annual Benefit, Payback Period, and 3-Year ROI for proposed engineering and Qlik reporting fixes.

---

## 2. Associative Star Schema & System Architecture

```mermaid
flowchart LR
    P["Dim_Plans (%PlanKey)"] --> S["Subscribers Hub (%SubscriberKey, %PlanKey, %NodeKey, %DateKey)"]
    N["Dim_Nodes (%NodeKey, Telecom_Circle)"] --> S
    C["Master_Calendar (%DateKey)"] --> S
    S --> B["Billing_Ledger (%SubscriberKey, %BillingRowKey)"]
    S --> T["Support_Tickets (%SubscriberKey)"]
    N --> I["Network_Incidents (%NodeKey)"]
```

- **Qlik Design Rule:** `Telecom_Circle` is stored exclusively in `Dim_Nodes` (stripped from `Subscribers` and `Network_Incidents`) so QlikView / Qlik Sense forms **zero synthetic keys** and **zero circular references**.

---

## 3. Data Dictionary & Hygiene Audit

### 3.1 Reconciled Table Inventory
| Table | Raw Rows | Clean Rows | Key Columns | Primary Hygiene Rule |
|---|---:|---:|---|---|
| `dim_plans` | 5 | 5 | `plan_id`, `plan_name`, `segment`, `arpu_usd`, `gross_margin` | Reference dimension |
| `dim_nodes` | 48 | 48 | `node_id`, `node_name`, `circle`, `hardware_gen`, `capacity_util_pct` | Reference dimension |
| `subscribers` | 12,405 | 12,000 | `subscriber_id`, `order_date`, `activation_date`, `billing_start_date`, `provisioning_delay_hrs`, `status` | Dropped 145 order retries (`ROW_NUMBER()`), filtered 260 NOC test accounts |
| `network_incidents` | 2,623 | 2,443 | `incident_id`, `node_id`, `severity`, `root_cause`, `downtime_mins`, `sla_breached_flag` | Deduplicated 180 SNMP alert storms `<=120s` (`LAG()`) |
| `support_tickets` | 6,377 | 5,774 | `ticket_id`, `subscriber_id`, `category`, `priority`, `resolution_hrs`, `agent_credit_issued_usd` | Filtered 110 test tickets, normalized casing, dropped 493 duplicate escalations |
| `billing_ledger` | 51,844 | 51,234 | `invoice_id`, `subscriber_id`, `billing_month`, `billed_amount_usd`, `premature_overcharge_usd`, `duplicate_credit_leak_usd`, `net_collected_usd` | Filtered 150 test rows, deduplicated 460 payment-retry invoices (`ROW_NUMBER()`) |

Both pure SQL views ([`sql/01_schema_and_cleaning.sql`](../sql/01_schema_and_cleaning.sql)) and Python ([`src/clean_pipeline.py`](../src/clean_pipeline.py)) reconcile to the exact same row counts (`12,000`, `2,443`, `5,774`, `51,234`).

---

## 4. Probable Root Causes & Proposed Systems Solutions

### Root Cause #1 — Provisioning-to-Billing Sync Defect (`>72h` Delays)
- **System Failure:** OMS invokes the Billing API on `order_date` instead of `ONT_Provisioned` (`activation_date`).
- **Evidence:** Among **2,633** delayed subscribers (`>72h`), **89.06%** suffered premature overcharges (`$16.25` avg; `$42,799` over 6 months). Billing disputes jumped **5.47x** (`9.83%` -> `53.78%`, $z = 45.73$, $p < 10^{-16}$) and churn jumped **2.22x** (`7.57%` -> `16.82%`, **$488,244** lost ARR).
- **Solution:** Trigger billing strictly on `ONT_Provisioned` + automated pro-rata waiver (**\$85,000 CapEx**, **\$12,000/yr OpEx** -> **\$278,733/yr net benefit**, **3.7-month payback**, **883.8% 3-Yr ROI**).

### Root Cause #2 — Congested Legacy OLT Nodes & Duplicate CRM/Billing Credits
- **System Failure:** Eight `Legacy-GPON-v1` nodes (`16.7%` of 48 nodes, `88.8%–96.9%` utilization) suffer chronic `Backhaul Congestion` and `OLT Power Fault` outages. Simultaneously, CRM and Billing lack a shared credit ledger, allowing agents to issue manual credits alongside automated SLA credits.
- **Evidence:** Ranked via SQL `RANK()`, the Top 8 hotspot nodes drive **72.88% of total network downtime** and **100% of SLA + duplicate credit notes** (`$19,182` pure duplicate leakage in 6 months).
- **Solution:** Upgrade Top 8 OLT nodes + implement CRM-to-Billing duplicate-credit API lock (**\$240,000 CapEx**, **\$28,000/yr OpEx** -> **\$128,054/yr net benefit**, **22.5-month payback**, **60.1% 3-Yr ROI**).

### Root Cause #3 — Repeat P1/P2 Ticket Velocity (`<=30 Days`)
- **System Failure:** Support lacks automated multi-ticket velocity alerts across P1/P2 incidents.
- **Evidence:** Using SQL `LAG()` on `support_tickets`, subscribers with `2+` P1/P2 tickets within 30 days (`n = 545`) churn at **32.11%** vs. **8.54%** baseline (**3.76x**, $z = 18.24$, $p < 10^{-16}$). High-ARPU `SME Dedicated` (`$179/mo`, `10.16%` churn) and `Enterprise DIA` (`$499/mo`) account for **$519,996** in lost ARR.
- **Solution:** Deploy Qlik Sheet 3 **Repeat-Ticket Early-Warning Queue** routing velocity-flagged accounts to Tier-2 NOC + Account Managers (**\$45,000 CapEx**, **\$10,000/yr OpEx** -> **\$35,234/yr net benefit**, **15.3-month payback**, **134.9% 3-Yr ROI**).

---

## 5. Blended 3-Year Business Case Summary

| Metric | Value |
|---|---:|
| **Total 1-Time CapEx** | **\$370,000** |
| **Ongoing Annual OpEx** | **\$50,000 / yr** |
| **Gross Annualized Benefit** | **\$492,021 / yr** |
| **Net Annual Benefit** | **\$442,021 / yr** |
| **Blended Payback Period** | **10.0 months** |
| **3-Year Cumulative Net Value** | **+\$956,062** |
| **3-Year Program ROI** | **258.4%** |

---

## 6. SQL & Qlik Ecosystem Reference
- **SQL Query Suite:** [`sql/02_telecom_rca_queries.sql`](../sql/02_telecom_rca_queries.sql) (8 production queries covering 6-table joins, `RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`, `LAG()`, rolling 30-day windows, and MoM deltas).
- **Qlik Load Script:** [`qlik/01_qlik_load_script.qvs`](../qlik/01_qlik_load_script.qvs) (`Mapping Load`, `ApplyMap`, `AutoNumber()`, `Master_Calendar`, zero synthetic keys).
- **Qlik Set Analysis & Wireframes:** [`qlik/02_qlik_set_analysis_and_report_spec.md`](../qlik/02_qlik_set_analysis_and_report_spec.md) (12 Set Analysis expressions + 3-sheet dashboard specification).
- **Printable PDF Guide & Interview Q&A:** [`deliverables/Telecom_ISP_Project_Documentation_and_Interview_Guide.pdf`](../deliverables/Telecom_ISP_Project_Documentation_and_Interview_Guide.pdf).
