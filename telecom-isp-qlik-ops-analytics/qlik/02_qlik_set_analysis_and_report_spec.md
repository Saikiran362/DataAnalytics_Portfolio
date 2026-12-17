# QlikView / Qlik Sense Set Analysis & Report Specification

This specification translates the **Telecom / ISP Billing Leakage, Network SLA & Churn Root-Cause** warehouse directly into **QlikView / Qlik Sense** associative expressions and a 3-sheet executive & operational reporting application.

---

## 1. Associative Data Model Architecture (Zero Synthetic Keys)

- **Hub Table:** `Subscribers` (`%SubscriberKey`, `%PlanKey`, `%NodeKey`, `%DateKey`)
- **Dimension Tables:** `Dim_Plans` (`%PlanKey`), `Dim_Nodes` (`%NodeKey`), `Master_Calendar` (`%DateKey`)
- **Fact Tables:** `Billing_Ledger` (`%SubscriberKey`), `Support_Tickets` (`%SubscriberKey`), `Network_Incidents` (`%NodeKey`)
- **Why no circular reference occurs:** `Telecom_Circle` resides *only* in `Dim_Nodes` (stripped from `Subscribers` and `Network_Incidents`), and `%DateKey` anchors cleanly to `Order_Date` while incident/ticket/billing dates remain non-key attributes.

---

## 2. Qlik Set Analysis Expression Library

| KPI Name | Qlik Expression (Set Analysis / Aggr) | Business Interpretation |
|---|---|---|
| **Net Collected Revenue ($)** | `Sum({<Payment_Status={'Paid'}>} Net_Collected_USD)` | Reconciled cash collected excluding disputed/written-off invoices |
| **Total Billing & Credit Leakage ($)** | `Sum(Premature_Overcharge_USD) + Sum(Duplicate_Credit_Leak_USD)` | Combined revenue leakage from order-date billing bug + duplicate CRM/billing credits |
| **Subscriber Churn Rate (%)** | `Count({<Is_Churned_Flag={1}>} DISTINCT %SubscriberKey) / Count(DISTINCT %SubscriberKey)` | Dynamic churn rate responding to any Circle, Plan, or Node selection |
| **Delayed Provisioning Churn (%)** | `Count({<Provisioning_Bucket={'Delayed (>72h)'}, Is_Churned_Flag={1}>} DISTINCT %SubscriberKey) / Count({<Provisioning_Bucket={'Delayed (>72h)'}>} DISTINCT %SubscriberKey)` | Isolates Root Cause #1 churn directly via Set Modifier |
| **Billing Dispute Rate (%)** | `Count({<Ticket_Category={'Billing Dispute'}>} DISTINCT %SubscriberKey) / Count(DISTINCT %SubscriberKey)` | Share of subscribers opening a billing dispute ticket |
| **Repeat P1/P2 At-Risk ARR ($)** | `Sum({<Repeat_Ticket_Risk_Flag={'Repeat P1/P2 (<=30d)'}, Is_Churned_Flag={0}>} Active_ARR_USD)` | Live ARR currently exposed to repeat P1/P2 ticket churn risk |
| **Node SLA Breach Rate (%)** | `Sum(Incident_SLA_Breached_Flag) / Count(Incident_ID)` | Operational reliability KPI across fiber OLT nodes |
| **Top 10 Worst Nodes (Downtime Hrs)** | `Aggr(If(Rank(Sum(Downtime_Mins)) <= 10, Sum(Downtime_Mins)/60), Node_Name)` | Dynamic ranking expression for worst-performing OLT nodes |
| **Support Handling Cost ($)** | `Sum(Ticket_Handling_Cost_USD)` | Direct CRM operational cost of preventable tickets |
| **MoM Collected Revenue Delta ($)** | `Sum({<MonthID={"$(=Max(MonthID))"}>} Net_Collected_USD) - Sum({<MonthID={"$(=Max(MonthID)-1)"}>} Net_Collected_USD)` | Month-over-Month revenue comparison using dollar-sign expansion |
| **Churn ARR Lost — Hotspot Nodes ($)** | `Sum({<Node_Health_Tier={'Hotspot Node'}>} Churned_ARR_Lost_USD)` | Financial churn impact attributable to chronic congested nodes |
| **Revenue Assurance Recovery Opportunity ($)** | `(Sum(Duplicate_Credit_Leak_USD) * 2) + (Sum({<Provisioning_Bucket={'Delayed (>72h)'}>} Churned_ARR_Lost_USD) * 0.55)` | Annualized recovery target used in the Business Case |

---

## 3. QlikView / Qlik Sense 3-Sheet Application Blueprint

### Sheet 1: Executive Financial & Churn Command Center
- **Filter Panes (Top Bar):** `Telecom_Circle`, `Customer_Segment`, `Plan_Name`, `Order_YearMonth`, `Provisioning_Bucket`
- **KPI Objects (5):** `Net Collected Revenue`, `Churned ARR Lost`, `Billing & Credit Leakage`, `Overall Churn %`, `Repeat-Ticket At-Risk ARR`
- **Visuals:**
  - *Combo Chart:* Monthly `Net_Collected_USD` (bars) vs. `Total_Credit_Note_USD` (line)
  - *Bar Chart:* `Churned_ARR_Lost_USD` by `Churn_Reason`
  - *Straight Table (Action List):* Circle-level Scorecard (`Subscribers`, `Delayed Prov %`, `Churn %`, `Duplicate Credit Leak $`, `Downtime Hrs`)

### Sheet 2: Operations & Network SLA Root-Cause Explorer
- **KPI Objects (4):** `Total Incidents`, `SLA Breach %`, `Total Downtime (Hrs)`, `Hotspot Node Churn %`
- **Visuals:**
  - *Scatter Plot:* `Node_Name` (`X = Node_Capacity_Util_Pct`, `Y = Downtime_Mins/60`, `Size = Active_ARR_USD`, `Color = Node_Health_Tier`)
  - *Ranked Straight Table:* Top 15 OLT Nodes with `Rank(Sum(Downtime_Mins))` and `SLA_Breaches`
  - *Stacked Bar:* `Downtime_Mins/60` by `Incident_Root_Cause` (`OLT Power Fault`, `Backhaul Congestion`, `Fiber Cut`, `Firmware Bug`)

### Sheet 3: Billing Leakage & Repeat-Ticket Escalation Queue
- **KPI Objects (4):** `Premature Overcharge $`, `Duplicate Credit Leak $`, `Billing Dispute Tickets`, `Repeat P1/P2 Churn %`
- **Visuals:**
  - *Grouped Bar:* `Billing Dispute %` & `Churn %` by `Provisioning_Bucket` (`<=48h` vs `49-72h` vs `>72h`)
  - *Daily Escalation Straight Table:* Active `SME` & `Enterprise` accounts flagged with `Repeat_Ticket_Risk_Flag = 'Repeat P1/P2 (<=30d)'` for immediate NOC/TAM outreach
