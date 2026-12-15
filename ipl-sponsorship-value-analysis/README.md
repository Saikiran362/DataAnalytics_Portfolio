# IPL Sponsorship Value Analysis — Cross-Platform Media Valuation & Commercial Strategy

A **Nielsen Sports–style commercial consulting & analytics project** evaluating **28 IPL sponsorship contracts** across **10 franchises**, **6 inventory asset tiers**, and **74 matches (70 League + 4 Playoffs)** across **Linear TV**, **OTT Streaming**, **Earned Social**, and **Fan Brand Lift**.

🔗 **[Open Live Interactive Dashboard (GitHub Pages)](https://saikiran362.github.io/DataAnalytics_Portfolio/ipl-sponsorship-value-analysis/dashboard/)**

> **Portfolio Note:** Built on a calibrated synthetic benchmark dataset modeled on publicly reported IPL commercial ranges, engineered so every metric reconciles 1:1 across **Python**, **SQLite**, **Excel**, **PowerPoint**, and the **Interactive HTML Dashboard**.

---

## Executive Summary (SCR Framework)

- **Situation:** Across the 10 IPL franchises, brands invest **₹606.9 Cr** annually across 6 inventory tiers (`Jersey Front`, `Jersey Back`, `Lead Arm / Sleeve`, `Helmet / Cap`, `Boundary LED`, and `Digital & Social Branded Content`). Total Equivalent Media Value (EMV) delivered reaches **₹920.7 Cr** (**1.52x** portfolio ROI, **₹86.5** weighted Blended CPM, **₹78.1** weighted CPE).
- **Complication:** Legacy flat-fee pricing ignores visual clutter, playoff probability, and digital activation. Nearly 1 in 3 contracts deliver **< 1.35x ROI**—driven by overcrowded Boundary LED slots (avg **5.4** brands in frame, Quality Index **18.4**, **0.91x** ROI) and unbundled Mega-Brand kit fees without playoff escalators.
- **Resolution:**
  - **For Brand Sponsors:** Reallocate 20–25% of standalone kit/LED spend into **Lead Arm Sleeve + Digital Content bundles** on **Challenger Playoff Contenders** (`SRH` **3.04x**, `RR` **2.38x**, `KKR` **2.27x**) and replace flat upfront fees with **80/20 Playoff Escalator Clauses**.
  - **For IPL Rights Holders:** Productize **"Kit + Co-Branded OTT/Social IP" bundles** (which lift sponsor ROI from **1.32x** to **2.24x** and Purchase Intent Lift from **8.7%** to **11.3%**) and reduce perimeter LED clutter to command **15–20%** renewal rate expansion.

---

## Nielsen-Style Valuation Methodology

### 1. Quality Index (`QI`, 0–100 Scale)
Raw broadcast screen time is discounted for real viewer attention:

$$\text{QI} = 100 \times \text{clip}\Big(\text{Prominence} \times \text{Clarity} \times \frac{1}{1 + 0.12(\text{Clutter} - 1)} \times (0.65 + 0.35 \cdot \text{LiveShare}) \times \text{Leverage},\; 0.05,\; 1.00\Big)$$

### 2. Cross-Platform Equivalent Media Value (`EMV`, INR Crores)
- **Linear TV EMV:** $(\text{Raw TV Sec} / 30) \times (\text{QI} / 100) \times ₹24.5\text{ Lakhs} \times (\text{TV Reach M} / 35\text{M})$
- **OTT Streaming EMV:** $(\text{OTT Quality Impressions M} \times ₹210\text{ CPM}) / 10{,}000$
- **Social Earned EMV:** $(\text{Social Engagements k} \times ₹18\text{ CPE}) / 10{,}000$
- **Sponsorship ROI Multiple:** $\text{Total EMV} \div \text{Annual Sponsorship Fee}$ (`>= 2.00x` High-ROI Bargain | `1.35x–1.99x` Fair Market Value | `< 1.35x` Overpriced / Under-Leveraged)

---

## Key Analytical Findings

| Asset Tier | Contracts | Avg Fee (₹ Cr) | Avg EMV (₹ Cr) | Avg Quality Index | Avg ROI Multiple | Blended CPM (₹) | CPE (₹) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Digital & Social Branded Content** | 3 | ₹4.73 Cr | ₹19.31 Cr | 79.2 | **4.02x** | **₹63.0** | **₹10.8** |
| **Lead Arm / Sleeve** | 5 | ₹10.58 Cr | ₹19.20 Cr | 34.5 | **1.88x** | ₹89.6 | ₹39.0 |
| **Jersey Front (Principal)** | 10 | ₹40.30 Cr | ₹60.41 Cr | 80.0 | **1.63x** | ₹84.1 | ₹199.7 |
| **Jersey Back (Lead)** | 5 | ₹18.44 Cr | ₹23.50 Cr | 47.2 | **1.39x** | ₹108.9 | ₹127.2 |
| **Helmet / Cap Front** | 2 | ₹7.35 Cr | ₹8.89 Cr | 25.4 | **1.21x** | ₹117.2 | ₹70.8 |
| **Boundary LED Perimeter** | 3 | ₹9.97 Cr | ₹9.11 Cr | 18.4 | **0.91x** | ₹131.9 | ₹220.1 |

### Statistical Validation (`scipy.stats`)
- **Playoff Stage Uplift:** Mean single-match sponsor EMV increases **+118.2%** from **₹2.07 Cr** (League) to **₹4.52 Cr** (Playoffs) — Welch $t = 3.672$ ($p = 0.00061$), Mann-Whitney $p = 4.09 \times 10^{-6}$.
- **Digital Bundling Multiplier:** Bundled deals (`n=14`) achieve **2.24x** mean ROI vs. **1.32x** unbundled (`n=14`, Welch $t = 2.769$, $p = 0.00642$), while boosting Purchase Intent Lift from **8.7%** to **11.3%** ($p = 0.00207$) and cutting weighted CPE from **₹217.6** to **₹44.0**.

---

## Consulting Deliverables & Tech Stack

| Deliverable | File Path | Purpose |
|---|---|---|
| **1. Formula-Driven Excel Model** | [`deliverables/IPL_Sponsorship_Valuation_Model.xlsx`](deliverables/IPL_Sponsorship_Valuation_Model.xlsx) | 6-tab valuation workbook (`Executive_Summary`, interactive `Scenario_Calculator` with 2-way sensitivity matrix, `Sponsor_Scorecard`, `Asset_Tier_Benchmarks`, `Franchise_Valuation`, `Valuation_Methodology`) |
| **2. Executive Consulting Deck** | [`deliverables/IPL_Sponsorship_Strategy_Deck.pptx`](deliverables/IPL_Sponsorship_Strategy_Deck.pptx) | 10-slide presentation with Action Titles, SCR framing, statistical evidence, and Brand & Rights Holder commercial roadmaps |
| **3. Interactive HTML Dashboard** | [Live Web App](https://saikiran362.github.io/DataAnalytics_Portfolio/ipl-sponsorship-value-analysis/dashboard/) \| [`dashboard/index.html`](dashboard/index.html) | Zero-dependency interactive browser explorer with live filters, SVG charts, sortable scorecard, and in-browser Deal Simulator |
| **4. SQLite Analytical Database** | [`sql/ipl_sponsorship.db`](sql/ipl_sponsorship.db) & [`sql/02_nielsen_kpi_queries.sql`](sql/02_nielsen_kpi_queries.sql) | Normalized schema, valuation views, and queries for CPM, CPE, Share-of-Voice, Category Saturation & Playoff Uplift |
| **5. Python & Jupyter Pipeline** | [`src/`](src/) & [`notebooks/01_ipl_sponsorship_valuation.ipynb`](notebooks/01_ipl_sponsorship_valuation.ipynb) | Reproducible data generation, valuation engine, hypothesis testing, and high-DPI visualizations |
| **6. Project Guide & Interview Playbook (PDF)** | [`deliverables/IPL_Sponsorship_Project_Guide_and_Interview_Prep.pdf`](deliverables/IPL_Sponsorship_Project_Guide_and_Interview_Prep.pdf) | 9-page consulting walkthrough, methodology breakdown, verified findings & 15 Nielsen Sports interview Q&As |

---

## Visual Preview

![Asset Tier ROI and Blended CPM](deliverables/charts/01_roi_by_asset_tier.png)
![Sponsor Value Matrix](deliverables/charts/02_sponsor_value_matrix.png)

---

## How to Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.generate_data
python -m src.analyze_valuation
python -m src.build_sql_db
python -m src.build_excel_model
python -m src.build_pptx_deck
python -m src.build_html_dashboard
```

Open [`dashboard/index.html`](dashboard/index.html) directly in any browser to explore the interactive scorecard and simulator.
