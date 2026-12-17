# Data Analytics & Commercial Strategy Portfolio

A curated portfolio of end-to-end data analytics, product growth, business intelligence, and commercial consulting case studies spanning **SQL**, **Python**, **Microsoft Excel**, **PowerPoint Storylining**, and **Interactive Web Dashboards**.

---

## Featured Projects

### 1. [IPL Sponsorship Value Analysis](ipl-sponsorship-value-analysis/)
*Nielsen Sports–style Cross-Platform Media Valuation & Commercial Strategy*

🔗 **[Launch Live Interactive Dashboard](https://saikiran362.github.io/DataAnalytics_Portfolio/ipl-sponsorship-value-analysis/dashboard/)**

- **Business Objective:** Evaluate 28 IPL sponsorship contracts (₹606.9 Cr annual spend) across 10 franchises, 6 inventory tiers, and 74 matches to quantify Equivalent Media Value (EMV), Blended CPM, Cost Per Engagement (CPE), and Playoff Uplift across **Linear TV**, **OTT Streaming**, **Earned Social**, and **Fan Brand Lift**.
- **Key Deliverables:**
  - **Excel Valuation & Scenario Model:** [`IPL_Sponsorship_Valuation_Model.xlsx`](ipl-sponsorship-value-analysis/deliverables/IPL_Sponsorship_Valuation_Model.xlsx) (6 tabs, live formulas, interactive `Scenario_Calculator` with 2-way sensitivity matrix)
  - **Executive Consulting Deck:** [`IPL_Sponsorship_Strategy_Deck.pptx`](ipl-sponsorship-value-analysis/deliverables/IPL_Sponsorship_Strategy_Deck.pptx) (10-slide SCR presentation with Action Titles and Brand / Rights Holder roadmaps)
  - **Interactive HTML Dashboard:** [Live Web App](https://saikiran362.github.io/DataAnalytics_Portfolio/ipl-sponsorship-value-analysis/dashboard/) | [`dashboard/index.html`](ipl-sponsorship-value-analysis/dashboard/index.html) (filterable browser explorer + live What-If Deal Simulator)
  - **SQL & Python Analytics:** [`sql/`](ipl-sponsorship-value-analysis/sql/), [`src/`](ipl-sponsorship-value-analysis/src/), and [`notebooks/`](ipl-sponsorship-value-analysis/notebooks/)
- **Key Findings:** ₹920.7 Cr Total EMV (**1.52x** portfolio ROI, **₹86.5** Blended CPM); Digital-bundled deals deliver **2.24x** ROI vs. **1.32x** unbundled ($p = 0.0064$); Playoff matches generate **+118.2%** higher single-match EMV ($p = 0.00061$).

---

### 2. [SaaS Product Funnel, Cohort Retention & A/B Testing Analysis](saas-product-funnel-ab-testing/)
*Product & Growth Analytics, Messy Telemetry Cleaning, Simpson's Paradox & LTV:CAC Economics*

🔗 **[Launch Live Interactive Dashboard](https://saikiran362.github.io/DataAnalytics_Portfolio/saas-product-funnel-ab-testing/dashboard/)**

- **Business Objective:** Clean **18,095** raw signups & **47,147** raw event logs (removing bots, webhook duplicates, SDK double-fires, and clock-skew artifacts), diagnose PLG onboarding bottlenecks, evaluate **Experiment `EXP-2025-04`** (Guided Onboarding Checklist across **6,262** users), and optimize channel **LTV:CAC** across **$978.4K** Active ARR.
- **Key Deliverables:**
  - **Excel LTV:CAC & Rollout Model:** [`SaaS_Growth_and_AB_Model.xlsx`](saas-product-funnel-ab-testing/deliverables/SaaS_Growth_and_AB_Model.xlsx) (5 tabs, live formulas, 2-way ARR sensitivity matrix & cohort heatmap)
  - **Executive Readout Deck:** [`SaaS_Growth_and_AB_Readout_Deck.pptx`](saas-product-funnel-ab-testing/deliverables/SaaS_Growth_and_AB_Readout_Deck.pptx) (9-slide SCR readout & 90-day roadmap)
  - **Interactive HTML Dashboard:** [Live Web App](https://saikiran362.github.io/DataAnalytics_Portfolio/saas-product-funnel-ab-testing/dashboard/) | [`dashboard/index.html`](saas-product-funnel-ab-testing/dashboard/index.html) (Funnel filters, Simpson's Paradox toggle, Cohort heatmap & ARR Rollout Simulator)
  - **SQLite Warehouse & Python Pipeline:** [`sql/`](saas-product-funnel-ab-testing/sql/), [`src/`](saas-product-funnel-ab-testing/src/), and [`notebooks/`](saas-product-funnel-ab-testing/notebooks/)
- **Key Findings:** `EXP-2025-04` passes SRM ($p = 0.3764$) but reveals **Simpson's Paradox**—Desktop lifts 14-day activation **+9.08 pp** ($p = 5.33 \times 10^{-9}$) and paid conversion **+5.29 pp** (**+$1.21M** projected 12-month ARR), while Mobile Web drops **-3.34 pp** and spikes support tickets **+4.94 pp**; Paid Social burns cash at **0.35x LTV:CAC** vs. **29.28x** for Product-Led Viral.

---

### 3. [Telecom / ISP Billing Leakage, Network SLA & Churn Root-Cause Analytics](telecom-isp-qlik-ops-analytics/)
*Business, Financial & Operations Systems RCA | Complex SQL (`JOIN`, `RANK`, `ROW_NUMBER`, `LAG`) & QlikView / Qlik Sense BI*

🔗 **[Launch Live Qlik Associative Dashboard](https://saikiran362.github.io/DataAnalytics_Portfolio/telecom-isp-qlik-ops-analytics/dashboard/)**

- **Business Objective:** Integrate Order Management, Network Operations, CRM Support, and Billing feeds (**12,000** clean subscribers, **48** OLT nodes, **51,234** invoices) to diagnose systems defects driving billing leakage and churn, architect a zero-synthetic-key **Qlik Associative Star Schema**, and quantify a **3-Year Business Case**.
- **Key Deliverables:**
  - **Detailed Documentation & Interview PDF:** [`Telecom_ISP_Project_Documentation_and_Interview_Guide.pdf`](telecom-isp-qlik-ops-analytics/deliverables/Telecom_ISP_Project_Documentation_and_Interview_Guide.pdf) | [`docs/PROJECT_DOCUMENTATION.md`](telecom-isp-qlik-ops-analytics/docs/PROJECT_DOCUMENTATION.md)
  - **Qlik Ecosystem Package:** [`01_qlik_load_script.qvs`](telecom-isp-qlik-ops-analytics/qlik/01_qlik_load_script.qvs) & [`02_qlik_set_analysis_and_report_spec.md`](telecom-isp-qlik-ops-analytics/qlik/02_qlik_set_analysis_and_report_spec.md)
  - **Excel Business Case & Executive Deck:** [`Telecom_ISP_Business_Case_and_RCA_Model.xlsx`](telecom-isp-qlik-ops-analytics/deliverables/Telecom_ISP_Business_Case_and_RCA_Model.xlsx) | [`Telecom_ISP_Systems_RCA_Deck.pptx`](telecom-isp-qlik-ops-analytics/deliverables/Telecom_ISP_Systems_RCA_Deck.pptx)
  - **Qlik-Style Associative Dashboard & SQL Suite:** [Live Web App](https://saikiran362.github.io/DataAnalytics_Portfolio/telecom-isp-qlik-ops-analytics/dashboard/) | [`sql/02_telecom_rca_queries.sql`](telecom-isp-qlik-ops-analytics/sql/02_telecom_rca_queries.sql)
- **Key Findings:** Order-Date billing bug on `>72h` delayed installs drives **5.47x** more billing disputes (`53.78%` vs. `9.83%`) and **2.22x** churn; Top **8** nodes (`16.7%`) drive **72.88%** of downtime and **100%** of duplicate credit leakage; Repeat P1/P2 tickets (`<=30d`) churn at **32.11%** (**3.76x**). Fixing all 3 systems defects yields **\$442,021/yr** net benefit (**10.0-mo payback**, **258.4% 3-Yr ROI**).

---

## Tech Stack Across Portfolio
- **Analytics & Modeling:** Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`), SQL (`SQLite` / `DuckDB`), QlikView / Qlik Sense (`.qvs`, Set Analysis), Jupyter
- **Consulting & BI Deliverables:** Microsoft Excel (`.xlsx` formula models & sensitivity tables), PowerPoint (`.pptx`), Interactive HTML/SVG Dashboards
