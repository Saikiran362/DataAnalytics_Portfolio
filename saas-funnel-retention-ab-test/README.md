# PulseFlow SaaS — PLG Funnel, Cohort Retention & A/B Experimentation Analytics

An end-to-end **Product & Growth Data Analytics case study** analyzing **18,095 raw signups (17,200 clean)**, **47,147 raw telemetry events (39,127 clean)**, **6,262 A/B experiment assignments**, and **1,206 active/churned subscriptions** (`$978,408` Active ARR) across a 5-stage Product-Led Growth (PLG) funnel.

🔗 **[Open Live Interactive Dashboard (GitHub Pages)](https://saikiran362.github.io/DataAnalytics_Portfolio/saas-funnel-retention-ab-test/dashboard/)**

> **Portfolio Note:** Built on a calibrated synthetic SaaS telemetry & billing dataset intentionally seeded with real-world data bugs (webhook duplicate signups, QA/bot bursts, inconsistent UTM strings, SDK double-fire pings, pre-signup clock skew, and negative refunded ledger rows). Every metric reconciles 1:1 across **Python**, **SQLite**, **Excel**, **PowerPoint**, and the **Interactive HTML Dashboard**.

---

## Executive Summary (SCR Framework)

- **Situation:** Across Jan–Jun 2025, PulseFlow acquired **17,200** clean PLG signups across 5 acquisition channels, converting **1,206** teams (**7.01%** trial-to-paid) for **$978,408** Active ARR. To unblock onboarding friction, Product ran **Experiment `EXP-2025-04`** (Guided Interactive Onboarding Checklist) on **6,262** signups across Apr–May 2025.
- **Complication:**
  1. **Activation Bottleneck:** **51.16%** of workspace creators drop off before completing their `First Key Action` (`80.77%` -> `39.45%` of signups).
  2. **Simpson's Paradox in A/B Test:** Headline results show a positive **+4.62 pp** 14-day activation lift (`p = 0.0002`), **but** segmenting by device exposes an opposite effect: **Desktop** surges **+9.08 pp** (`p = 5.33e-9`) and **+5.29 pp** paid conversion, whereas **Mobile Web** drops **-3.34 pp** and spikes 14-day support tickets by **+4.94 pp** (`7.80%` -> `12.74%`, `p = 0.00018`).
  3. **Paid Social Cash Burn:** Paid Social consumes **$97,376** (28.7% of 6-month acquisition spend) for just **1.89%** paid conversion, **10.92%** monthly churn, and **0.35x LTV:CAC** (26.4-month payback).
- **Resolution:**
  - **Ship `EXP-2025-04` to Desktop Immediately:** Projected **+$1,205,725** incremental ARR over 12 months (**+1,204** new paying teams at `$1,001` blended ARPA), validated with **zero novelty decay** across 9 experiment weeks.
  - **Rollback Mobile Web Modal:** Hold Mobile Web rollout and redesign as a single-screen 1-tap template starter before re-testing.
  - **Reallocate Paid Social Spend:** Shift 70%+ of Paid Social budget into **Product-Led Viral** (`29.28x` LTV:CAC) and **Organic / SEO** (`9.52x` LTV:CAC), reinforced by post-activation `Team Invite` prompts (which triple paid conversion from **8.03%** to **27.40%**).

---

## Data Hygiene & SQL Reconciliation Audit

Both [`sql/01_schema_and_cleaning.sql`](sql/01_schema_and_cleaning.sql) (pure SQL CTEs + `ROW_NUMBER()` / `LAG()` window functions) and [`src/clean_pipeline.py`](src/clean_pipeline.py) reconcile to the exact same clean row counts:

| Table | Quality Rule Applied | Rows Affected | Action |
|---|---|---:|---|
| `users` | Raw rows ingested | 18,095 | Baseline |
| `users` | Duplicate `user_id` (webhook retries) | 115 | Dropped |
| `users` | Internal QA / bot accounts | 780 | Filtered out |
| `users` | Missing / unstandardized UTM channels | 239 | Normalized |
| **`users`** | **Final clean users** | **17,200** | **Retained** |
| `events` | Raw events ingested | 47,147 | Baseline |
| `events` | Orphan / bot user events | 3,580 | Filtered out |
| `events` | Pre-signup clock-skew events | 240 | Filtered out |
| `events` | SDK double-fire duplicates (`<= 10s`) | 4,200 | Deduplicated |
| `events` | Null `device_type` backfilled | 500 | Imputed |
| **`events`** | **Final clean events** | **39,127** | **Retained** |
| `experiments` | QA/bot or duplicate assignments | 65 | Filtered out (`6,327` -> `6,262`) |
| `subscriptions` | Negative MRR / refunded ledger anomalies | 42 | Excluded (`1,248` -> `1,206`) |

---

## Key Analytical Findings

### 1. PLG Funnel & "Aha Moment" Multiplier
- **Funnel Progression:** `Signup (17,200 | 100%)` -> `Workspace Created (13,893 | 80.8%)` -> `Activated (6,785 | 39.5%)` -> `Aha! Team Invite (3,412 | 19.8%)` -> `Paid Conversion (1,206 | 7.01%)`.
- **Aha Moment (`team_invite_sent`):**
  - **Activated Only (No Invite, `n=3,373`):** **8.03%** paid conversion, **4.12%** Day-30 retention.
  - **Activated + Team Invite (`n=3,412`):** **27.40%** paid conversion (**+19.37 pp**, $z = 20.87$, $p < 10^{-16}$), **18.05%** Day-30 retention (**4.4x** higher).

### 2. A/B Experiment Rigor (`EXP-2025-04`)
- **Sample Ratio Mismatch (SRM):** Control `3,096` vs. Treatment `3,166` ($\chi^2 = 0.7825$, $p = 0.3764$ -> **PASS**).

| Segment | Ctrl N | Treat N | 14d Activation Lift | Paid Conv. Lift | 14d Support Guardrail | Median TTC (Ctrl -> Treat) | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| **Overall (Blended)** | 3,096 | 3,166 | **+4.62 pp** ($p=2.0\times10^{-4}$) | **+2.99 pp** ($p=1.1\times10^{-5}$) | +0.92 pp ($p=0.166$) | 6.02m -> 4.42m | Misleading |
| **Desktop** | 2,058 | 2,075 | **+9.08 pp** ($p=5.3\times10^{-9}$) | **+5.29 pp** ($p=1.1\times10^{-8}$) | **-1.21 pp** ($p=0.100$) | **6.23m -> 3.95m** | **SHIP** |
| **Mobile Web** | 1,038 | 1,091 | **-3.34 pp** ($p=0.070$) | **-1.32 pp** ($p=0.117$) | **+4.94 pp** ($p=0.00018$) | **5.60m -> 8.69m** | **ROLLBACK** |

### 3. Channel Unit Economics (`LTV:CAC`)
| Acquisition Channel | Signups | Paid Cust. | Paid Conv % | 6m Spend | CAC / Paid | LTV | LTV:CAC | Payback | Active ARR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Product-Led Viral** | 3,482 | 350 | 10.05% | \$14,624 | \$41.78 | \$1,223 | **29.28x** | 0.6 mo | \$294,372 |
| **Organic / SEO** | 5,970 | 477 | 7.99% | \$50,745 | \$106.38 | \$1,013 | **9.52x** | 1.5 mo | \$378,756 |
| **Paid Search** | 3,721 | 225 | 6.05% | \$104,188 | \$463.06 | \$1,181 | **2.55x** | 6.7 mo | \$183,888 |
| **Outbound Sales** | 1,163 | 100 | 8.60% | \$72,106 | \$721.06 | \$1,575 | **2.18x** | 11.2 mo | \$83,556 |
| **Paid Social** | 2,864 | 54 | 1.89% | \$97,376 | \$1,803.26 | \$626 | **0.35x** | 26.4 mo | \$37,836 |

---

## Deliverables & Tech Stack

| Deliverable | File Path | Purpose |
|---|---|---|
| **1. Formula-Driven Excel Model** | [`deliverables/PulseFlow_SaaS_Growth_and_AB_Model.xlsx`](deliverables/PulseFlow_SaaS_Growth_and_AB_Model.xlsx) | 5-tab workbook (`Executive_Summary`, `AB_Test_Calculator` with 2-way ARR sensitivity matrix, `PLG_Funnel_&_Aha`, `Cohort_Retention`, `Channel_Unit_Economics`) |
| **2. Executive Readout Deck** | [`deliverables/PulseFlow_Growth_and_AB_Readout_Deck.pptx`](deliverables/PulseFlow_Growth_and_AB_Readout_Deck.pptx) | 9-slide SCR & Action-Title presentation covering data hygiene, funnel leaks, Simpson's Paradox, unit economics & 90-day roadmap |
| **3. Interactive HTML Dashboard** | [Live Web App](https://saikiran362.github.io/DataAnalytics_Portfolio/saas-funnel-retention-ab-test/dashboard/) \| [`dashboard/index.html`](dashboard/index.html) | Zero-dependency interactive explorer with funnel filters, A/B segment toggle, SVG novelty & retention charts, and ARR Rollout Simulator |
| **4. SQLite Analytical Warehouse** | [`sql/saas_growth.db`](sql/saas_growth.db) \| [`sql/01_schema_and_cleaning.sql`](sql/01_schema_and_cleaning.sql) \| [`sql/02_product_analytics_queries.sql`](sql/02_product_analytics_queries.sql) | SQL-native deduplication views + 7 interview-grade product, cohort, SRM, Simpson's Paradox & LTV:CAC queries |
| **5. Python & Jupyter Pipeline** | [`src/`](src/) \| [`notebooks/01_saas_funnel_retention_ab_analysis.ipynb`](notebooks/01_saas_funnel_retention_ab_analysis.ipynb) | Reproducible messy data generator, cleaning pipeline, `scipy.stats` testing, and high-DPI charts |

---

## Visual Preview

![PLG Funnel and Aha Moment Multiplier](deliverables/charts/01_plg_funnel_and_aha_multiplier.png)
![Cohort Retention Heatmap](deliverables/charts/02_cohort_retention_heatmap.png)
![EXP-2025-04 Simpson's Paradox](deliverables/charts/03_ab_test_simpsons_paradox.png)
![Channel LTV:CAC Matrix](deliverables/charts/04_channel_ltv_cac_matrix.png)

---

## How to Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.generate_data
python -m src.clean_pipeline
python -m src.build_sql_db
python -m src.analyze_growth
python -m src.build_excel_model
python -m src.build_pptx_deck
python -m src.build_notebook
python -m src.build_html_dashboard
```

Open [`dashboard/index.html`](dashboard/index.html) directly in any browser to explore the funnel filters, A/B experiment readout, cohort heatmap, and ARR simulator.
