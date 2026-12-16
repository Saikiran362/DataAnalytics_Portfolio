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

### 2. [PulseFlow SaaS — PLG Funnel, Cohort Retention & A/B Experimentation](saas-funnel-retention-ab-test/)
*Product & Growth Analytics, Messy Telemetry Cleaning, Simpson's Paradox & LTV:CAC Economics*

🔗 **[Launch Live Interactive Dashboard](https://saikiran362.github.io/DataAnalytics_Portfolio/saas-funnel-retention-ab-test/dashboard/)**

- **Business Objective:** Clean **18,095** raw signups & **47,147** raw event logs (removing bots, webhook duplicates, SDK double-fires, and clock-skew artifacts), diagnose PLG onboarding bottlenecks, evaluate **Experiment `EXP-2025-04`** (Guided Onboarding Checklist across **6,262** users), and optimize channel **LTV:CAC** across **$978.4K** Active ARR.
- **Key Deliverables:**
  - **Excel LTV:CAC & Rollout Model:** [`PulseFlow_SaaS_Growth_and_AB_Model.xlsx`](saas-funnel-retention-ab-test/deliverables/PulseFlow_SaaS_Growth_and_AB_Model.xlsx) (5 tabs, live formulas, 2-way ARR sensitivity matrix & cohort heatmap)
  - **Executive Readout Deck:** [`PulseFlow_Growth_and_AB_Readout_Deck.pptx`](saas-funnel-retention-ab-test/deliverables/PulseFlow_Growth_and_AB_Readout_Deck.pptx) (9-slide SCR readout & 90-day roadmap)
  - **Interactive HTML Dashboard:** [Live Web App](https://saikiran362.github.io/DataAnalytics_Portfolio/saas-funnel-retention-ab-test/dashboard/) | [`dashboard/index.html`](saas-funnel-retention-ab-test/dashboard/index.html) (Funnel filters, Simpson's Paradox toggle, Cohort heatmap & ARR Rollout Simulator)
  - **SQLite Warehouse & Python Pipeline:** [`sql/`](saas-funnel-retention-ab-test/sql/), [`src/`](saas-funnel-retention-ab-test/src/), and [`notebooks/`](saas-funnel-retention-ab-test/notebooks/)
- **Key Findings:** `EXP-2025-04` passes SRM ($p = 0.3764$) but reveals **Simpson's Paradox**—Desktop lifts 14-day activation **+9.08 pp** ($p = 5.33 \times 10^{-9}$) and paid conversion **+5.29 pp** (**+$1.21M** projected 12-month ARR), while Mobile Web drops **-3.34 pp** and spikes support tickets **+4.94 pp**; Paid Social burns cash at **0.35x LTV:CAC** vs. **29.28x** for Product-Led Viral.

---

## Tech Stack Across Portfolio
- **Analytics & Modeling:** Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`), SQL (`SQLite` / `DuckDB`), Jupyter
- **Consulting & BI Deliverables:** Microsoft Excel (`.xlsx` formula models & sensitivity tables), PowerPoint (`.pptx`), Interactive HTML/SVG Dashboards
