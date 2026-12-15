"""Build a detailed, consulting-grade Project Walkthrough & Interview Prep PDF:
deliverables/IPL_Sponsorship_Project_Guide_and_Interview_Prep.pdf
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
import pandas as pd

from src.config import CHARTS_DIR, DATA_PROCESSED_DIR, DELIVERABLES_DIR


def build_html(
    sponsor_df: pd.DataFrame,
    asset_df: pd.DataFrame,
    franchise_df: pd.DataFrame,
    stats: dict,
) -> str:
    pt = stats["portfolio_totals"]
    po = stats["playoff_vs_league_emv"]
    bd = stats["digital_bundle_vs_unbundled"]
    cs = stats["category_saturation_vs_recall"]

    asset_rows_html = "\n".join(
        f"""
        <tr>
          <td><strong>{r['asset_name']}</strong></td>
          <td class="num">{int(r['contract_count'])}</td>
          <td class="num">₹{r['avg_fee_cr']:.2f}</td>
          <td class="num">₹{r['avg_emv_cr']:.2f}</td>
          <td class="num">{r['avg_quality_index']:.1f}</td>
          <td class="num"><strong>{r['avg_roi_multiple']:.2f}x</strong></td>
          <td class="num">₹{r['avg_blended_cpm_inr']:.1f}</td>
          <td class="num">₹{r['avg_cpe_inr']:.1f}</td>
        </tr>
        """
        for _, r in asset_df.iterrows()
    )

    top5_html = "\n".join(
        f"""
        <tr>
          <td><strong>{r['brand_name']}</strong> ({r['franchise_id']})</td>
          <td>{r['asset_name']}</td>
          <td class="num">₹{r['annual_fee_cr']:.1f} Cr</td>
          <td class="num">₹{r['total_emv_cr']:.1f} Cr</td>
          <td class="num"><span class="pill green">{r['roi_multiple']:.2f}x</span></td>
        </tr>
        """
        for _, r in sponsor_df.head(5).iterrows()
    )

    bot5_html = "\n".join(
        f"""
        <tr>
          <td><strong>{r['brand_name']}</strong> ({r['franchise_id']})</td>
          <td>{r['asset_name']}</td>
          <td class="num">₹{r['annual_fee_cr']:.1f} Cr</td>
          <td class="num">₹{r['total_emv_cr']:.1f} Cr</td>
          <td class="num"><span class="pill red">{r['roi_multiple']:.2f}x</span></td>
        </tr>
        """
        for _, r in sponsor_df.tail(5).iloc[::-1].iterrows()
    )

    chart1_uri = (CHARTS_DIR / "01_roi_by_asset_tier.png").resolve().as_uri()
    chart2_uri = (CHARTS_DIR / "02_sponsor_value_matrix.png").resolve().as_uri()
    chart4_uri = (CHARTS_DIR / "04_franchise_reach_vs_yield.png").resolve().as_uri()
    chart5_uri = (CHARTS_DIR / "05_playoff_uplift_distribution.png").resolve().as_uri()
    chart6_uri = (CHARTS_DIR / "06_category_saturation_vs_brand_lift.png").resolve().as_uri()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>IPL Sponsorship Value Analysis — Project Guide & Interview Prep</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 15mm 16mm 15mm;
    @bottom-left {{
      content: "IPL Sponsorship Value Analysis — Project Guide & Interview Playbook";
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 8pt;
      color: #64748B;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 8pt;
      font-weight: 600;
      color: #0B1F3A;
    }}
  }}
  @page :first {{
    margin: 0;
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #0F172A;
    font-size: 9.6pt;
    line-height: 1.48;
    margin: 0;
    padding: 0;
  }}

  /* Cover Page */
  .cover {{
    width: 100%;
    height: 297mm;
    background: linear-gradient(155deg, #0B1F3A 0%, #143A66 70%, #0E4D64 100%);
    color: #FFFFFF;
    padding: 36mm 22mm 24mm 22mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    position: relative;
  }}
  .cover-bar {{
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 8mm;
    background: #008B8B;
  }}
  .cover-kicker {{
    font-size: 10pt;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: #34D399;
    text-transform: uppercase;
    margin-bottom: 10px;
  }}
  .cover h1 {{
    font-size: 27pt;
    line-height: 1.15;
    margin: 0 0 14px 0;
    font-weight: 800;
  }}
  .cover-sub {{
    font-size: 12pt;
    color: #CBD5E1;
    max-width: 520px;
    margin-bottom: 26px;
  }}
  .cover-links {{
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.22);
    border-left: 4px solid #00B4D8;
    border-radius: 6px;
    padding: 14px 16px;
    font-size: 9.5pt;
    line-height: 1.65;
  }}
  .cover-links strong {{ color: #7DD3FC; }}
  .cover-kpis {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 10px;
    margin-top: 22px;
  }}
  .ckpi {{
    background: rgba(11, 31, 58, 0.72);
    border: 1px solid rgba(255,255,255,0.2);
    border-top: 3px solid #10B981;
    border-radius: 6px;
    padding: 10px 8px;
    text-align: center;
  }}
  .ckpi .lbl {{ font-size: 7.2pt; color: #CBD5E1; text-transform: uppercase; font-weight: 700; }}
  .ckpi .val {{ font-size: 14pt; font-weight: 800; color: #FFFFFF; margin-top: 4px; }}
  .cover-foot {{
    font-size: 8.5pt;
    color: #94A3B8;
    border-top: 1px solid rgba(255,255,255,0.18);
    padding-top: 10px;
    display: flex;
    justify-content: space-between;
  }}

  /* Content Headings */
  h2.sec-title {{
    font-size: 14pt;
    color: #0B1F3A;
    border-bottom: 2.5px solid #008B8B;
    padding-bottom: 4px;
    margin: 16px 0 10px 0;
    page-break-after: avoid;
  }}
  h3.sub-title {{
    font-size: 10.8pt;
    color: #143A66;
    margin: 12px 0 6px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px 0; }}
  ul, ol {{ margin: 4px 0 10px 18px; padding: 0; }}
  li {{ margin-bottom: 4px; }}

  /* Boxes */
  .callout {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #008B8B;
    border-radius: 6px;
    padding: 10px 12px;
    margin: 8px 0 12px 0;
    break-inside: avoid;
  }}
  .callout.navy {{ border-left-color: #0B1F3A; }}
  .callout.emerald {{ border-left-color: #10B981; background: #F0FDF4; }}
  .callout.amber {{ border-left-color: #D97706; background: #FFFBEB; }}
  .callout-title {{ font-weight: 700; color: #0B1F3A; margin-bottom: 4px; font-size: 10pt; }}

  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 8px 0;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 10px;
    margin: 8px 0;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.6pt;
    margin: 8px 0 12px 0;
    break-inside: avoid;
  }}
  thead th {{
    background: #0B1F3A;
    color: #FFFFFF;
    padding: 6px 7px;
    text-align: left;
    font-weight: 600;
  }}
  thead th.num, tbody td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tbody td {{
    padding: 5.5px 7px;
    border-bottom: 1px solid #E2E8F0;
  }}
  tbody tr:nth-child(even) {{ background: #F8FAFC; }}

  .pill {{
    display: inline-block;
    padding: 1px 6px;
    border-radius: 999px;
    font-size: 7.8pt;
    font-weight: 700;
  }}
  .pill.green {{ background: #D1FAE5; color: #065F46; }}
  .pill.red {{ background: #FEE2E2; color: #991B1B; }}

  .formula-box {{
    background: #0F172A;
    color: #E2E8F0;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 8.4pt;
    padding: 9px 11px;
    border-radius: 6px;
    margin: 6px 0 10px 0;
    break-inside: avoid;
    line-height: 1.5;
  }}

  .chart-wrap {{
    text-align: center;
    margin: 8px 0 12px 0;
    break-inside: avoid;
  }}
  .chart-wrap img {{
    max-width: 100%;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 4px;
    background: #FFFFFF;
  }}
  .chart-cap {{
    font-size: 8pt;
    color: #475569;
    margin-top: 3px;
    font-style: italic;
  }}

  /* Q&A Cards */
  .qa-card {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 9px 11px;
    margin-bottom: 9px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .qa-q {{
    font-weight: 700;
    color: #0B1F3A;
    font-size: 9.6pt;
    margin-bottom: 4px;
  }}
  .qa-tag {{
    display: inline-block;
    background: #E0F2FE;
    color: #0369A1;
    font-size: 7.2pt;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
    margin-right: 6px;
    text-transform: uppercase;
  }}
  .qa-a {{ color: #1E293B; font-size: 9.2pt; }}

  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- ==================== COVER PAGE ==================== -->
<div class="cover">
  <div class="cover-bar"></div>
  <div>
    <div class="cover-kicker">Nielsen Sports Consulting &amp; Data Analyst Portfolio</div>
    <h1>IPL Sponsorship Value Analysis:<br/>Complete Project Guide &amp; Interview Playbook</h1>
    <div class="cover-sub">
      End-to-end commercial valuation methodology, multi-source data architecture, verified model findings,
      live demo script, and 15 high-probability consulting &amp; technical interview Q&amp;As.
    </div>

    <div class="cover-links">
      <div><strong>GitHub Repository:</strong> https://github.com/Saikiran362/DataAnalytics_Portfolio</div>
      <div><strong>Live Interactive Dashboard:</strong> https://saikiran362.github.io/DataAnalytics_Portfolio/ipl-sponsorship-value-analysis/dashboard/</div>
      <div><strong>Core Deliverables:</strong> Formula-Driven Excel Model (.xlsx) &bull; 10-Slide Strategy Deck (.pptx) &bull; SQLite DB (.db) &bull; Python Pipeline &amp; Notebook</div>
    </div>

    <div class="cover-kpis">
      <div class="ckpi"><div class="lbl">Contracts Analyzed</div><div class="val">{pt['total_contracts']}</div></div>
      <div class="ckpi"><div class="lbl">Annual Rights Spend</div><div class="val">₹{pt['total_annual_spend_cr']:.1f} Cr</div></div>
      <div class="ckpi"><div class="lbl">Delivered EMV</div><div class="val">₹{pt['total_emv_cr']:.1f} Cr</div></div>
      <div class="ckpi"><div class="lbl">Portfolio ROI</div><div class="val">{pt['portfolio_roi_multiple']:.2f}x</div></div>
      <div class="ckpi"><div class="lbl">Blended CPM</div><div class="val">₹{pt['weighted_blended_cpm_inr']:.1f}</div></div>
    </div>
  </div>

  <div class="cover-foot">
    <span>Prepared for Sports Strategy, Media Rights &amp; Sponsorship Analytics Interviews</span>
    <span>10 Franchises &bull; 6 Asset Tiers &bull; 74 Matches (70 League + 4 Playoffs)</span>
  </div>
</div>

<!-- ==================== SECTION 1: INTERVIEW SCRIPTS ==================== -->
<h2 class="sec-title">1. How to Explain This Project in an Interview (SCR Playbook)</h2>
<p>
  Consulting interviewers (especially at <strong>Nielsen Sports</strong>) evaluate <strong>problem definition, storylining, and commercial judgment</strong>
  before code. Always open with the business problem and quantified recommendations—never start with <em>"I imported pandas..."</em>.
</p>

<div class="callout emerald">
  <div class="callout-title">The 60-Second Elevator Pitch (Situation &ndash; Complication &ndash; Resolution)</div>
  <p><strong>Situation:</strong> "I built a cross-platform commercial valuation model for the IPL covering 28 brand contracts across 10 franchises and 74 matches, totaling ₹606.9 Cr in annual spend across Linear TV, OTT streaming, earned social, and fan brand lift."</p>
  <p><strong>Complication:</strong> "Legacy sponsorship pricing relies on flat upfront fees and raw logo seconds, ignoring visual clutter, playoff variance, and digital activation. My model reveals that while total EMV reached ₹920.7 Cr (1.52x portfolio ROI), nearly 1 in 3 contracts returned below 1.35x—driven by overcrowded Boundary LED slots (0.91x ROI) and unbundled Mega-Brand kit fees."</p>
  <p style="margin-bottom:0;"><strong>Resolution:</strong> "I built an executive PowerPoint deck, a formula-driven Excel scenario simulator, and a live web dashboard recommending that brands shift 20&ndash;25% of flat kit spend into Digital-Bundled Lead Arm Sleeves with 80/20 playoff escalator clauses, while rights holders package OTT/Social IP with physical kits to unlock 15&ndash;20% renewal premiums."</p>
</div>

<h3 class="sub-title">The 3-Minute Structured Walkthrough &amp; Live Screen-Share Order</h3>
<ol>
  <li><strong>Business Framing (30s):</strong> Explain both client sides—<em>Brand Sponsors</em> asking "Where should we allocate ₹10&ndash;60 Cr for maximum ROI &amp; brand lift?" and <em>IPL Rights Holders</em> asking "Which inventory is underpriced and how do we bundle digital IP?"</li>
  <li><strong>Methodology &amp; Data Architecture (45s):</strong> Walk through the 6-table relational model (SQLite + Python) and explain why raw screen seconds are discounted by the <strong>5-factor Quality Index (QI)</strong> before computing TV, OTT, and Social EMV.</li>
  <li><strong>Statistical Proof &amp; Findings (45s):</strong> Highlight the 3 headline proofs: Digital Content (<strong>4.02x</strong>) &amp; Lead Arm (<strong>1.88x</strong>) beating Boundary LED (<strong>0.91x</strong>); Digital Bundling lifting ROI from <strong>1.32x to 2.24x</strong> (p = 0.0064); and Playoff EMV jumping <strong>+118.2%</strong> per match (p = 0.00061).</li>
  <li><strong>Deliverables Demo (60s):</strong> Share screen in this exact order:
    <ul>
      <li><strong>Step A &mdash; PowerPoint Deck:</strong> Show Action Titles, SCR Executive Summary, and Brand vs. Rights Holder playbooks.</li>
      <li><strong>Step B &mdash; Excel <code>Scenario_Calculator</code>:</strong> Change the Sponsor ID dropdown and highlight the live <strong>2-way Fee vs. Uplift sensitivity matrix</strong>.</li>
      <li><strong>Step C &mdash; Live GitHub Pages Dashboard:</strong> Filter to <code>SRH</code> or <code>Digital Bundle</code> and drag the What-If simulator sliders.</li>
    </ul>
  </li>
</ol>

<!-- ==================== SECTION 2: DATA & TECH STACK ==================== -->
<div class="page-break"></div>
<h2 class="sec-title">2. Multi-Source Data Architecture &amp; Tech Stack</h2>
<p>
  To prove end-to-end analyst versatility matching the job description, every metric reconciles <strong>1:1</strong> across Python, SQLite, Excel formulas, PowerPoint charts, and the browser dashboard.
</p>

<table>
  <thead>
    <tr>
      <th>Layer / File</th>
      <th>Role &amp; Rows</th>
      <th>Why It Matters for a Consulting / Data Analyst Role</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>data/raw/franchises.csv</code></td>
      <td>10 IPL Teams</td>
      <td>Segments franchises into Legacy Mega-Brands (MI, CSK, RCB), Challenger Contenders (KKR, SRH, RR, GT), and Emerging Value (LSG, DC, PBKS) with playoff flags &amp; social followers.</td>
    </tr>
    <tr>
      <td><code>data/raw/asset_tiers.csv</code></td>
      <td>6 Inventory Tiers</td>
      <td>Defines placement prominence weights (1.00 Principal Front down to 0.43 Boundary LED), base clarity, and typical clutter counts.</td>
    </tr>
    <tr>
      <td><code>data/raw/sponsors.csv</code></td>
      <td>28 Brand Contracts</td>
      <td>Maps brand category, contracted franchise, asset tier, annual rights fee (₹4.2&ndash;64.0 Cr), and whether digital IP rights are bundled.</td>
    </tr>
    <tr>
      <td><code>data/raw/matches.csv</code></td>
      <td>74 Season Matches</td>
      <td>Full 70-match League schedule (14 per team) plus 4 Playoffs (Q1, Eliminator, Q2, Final) with TV reach, OTT views, and match closeness index.</td>
    </tr>
    <tr>
      <td><code>data/raw/exposure_logs.csv</code></td>
      <td>416 Match &times; Sponsor Logs</td>
      <td>Granular broadcast seconds, OTT brand impressions, visual clarity, competing frame clutter, live-action share, and social mentions/engagements.</td>
    </tr>
    <tr>
      <td><code>data/raw/fan_brand_survey.csv</code></td>
      <td>28 Post-Season Surveys</td>
      <td>Nielsen-style brand lift tracking: Aided Recall %, Unaided Recall %, Brand Favorability Lift %, and Purchase Intent Lift %.</td>
    </tr>
    <tr>
      <td><code>sql/ipl_sponsorship.db</code></td>
      <td>SQLite + SQL Views</td>
      <td>Normalized relational schema + analytical queries for Blended CPM, CPE, Share-of-Voice, Category Saturation, and Playoff Uplift.</td>
    </tr>
    <tr>
      <td><code>deliverables/*.xlsx &amp; .pptx</code></td>
      <td>Excel + PowerPoint</td>
      <td>Formula-driven 6-tab Valuation &amp; Scenario Workbook + 10-slide Executive Consulting Strategy Deck.</td>
    </tr>
  </tbody>
</table>

<!-- ==================== SECTION 3: VALUATION METHODOLOGY ==================== -->
<div class="page-break"></div>
<h2 class="sec-title">3. Nielsen-Style Valuation Methodology (Equations &amp; Unit Math)</h2>

<div class="callout navy">
  <div class="callout-title">Step 1: Quality Index (QI, 0&ndash;100 Scale) &mdash; Adjusting Raw Seconds for Viewer Attention</div>
  <p>Raw duration overvalues cluttered or background placements. Each match exposure is weighted across five attention drivers:</p>
  <div class="formula-box">
QI = 100 &times; CLIP( Prominence_Weight &times; Clarity_Score &times; Clutter_Discount &times; Live_Multiplier &times; Match_Leverage,  0.05,  1.00 )

&bull; Clutter_Discount  = 1 / (1 + 0.12 &times; (Clutter_Count - 1))     [5.4 brands on Boundary LED cuts value by ~35%]
&bull; Live_Multiplier   = 0.65 + 0.35 &times; Live_Play_Share             [Live action weighted higher than static replays]
&bull; Match_Leverage    = 0.85 + 0.30 &times; Closeness + (0.15 if Playoff) [Thrillers &amp; knockouts command peak attention]
  </div>
</div>

<div class="callout">
  <div class="callout-title">Step 2: Cross-Platform Equivalent Media Value (EMV in INR Crores)</div>
  <p>Once quality-adjusted, exposure is priced against standard media buying benchmarks (note: <strong>1 Crore = 10,000,000 INR</strong>):</p>
  <div class="formula-box">
&bull; Linear TV EMV (Cr)   = (Raw_TV_Seconds / 30) &times; (QI / 100) &times; ₹0.245 Cr &times; (TV_Reach_M / 35.0)
                          [Anchored at ₹24.5 Lakhs per 30-sec spot at 35M benchmark TV reach]
&bull; OTT Digital EMV (Cr) = (OTT_Brand_Impressions_M &times; (QI / 100) &times; ₹210 CPM) / 10,000
                          [1M impressions &times; ₹210 CPM = 1,000 &times; ₹210 = ₹210,000 = ₹0.021 Cr]
&bull; Social Earned EMV    = (Social_Engagements_k &times; ₹18 CPE) / 10,000
                          [1,000 engagements &times; ₹18 CPE = ₹18,000 = ₹0.0018 Cr]
&bull; Total EMV (Cr)       = TV_EMV + OTT_EMV + Social_EMV
  </div>
</div>

<div class="grid-3">
  <div class="callout emerald" style="margin:0;">
    <div class="callout-title">ROI Multiple &amp; Verdicts</div>
    <p><strong>ROI = Total EMV &divide; Annual Fee</strong></p>
    <p style="margin-bottom:0;">&ge; 2.00x: High-ROI Bargain<br/>1.35x&ndash;1.99x: Fair Market Value<br/>&lt; 1.35x: Overpriced / Under-Leveraged</p>
  </div>
  <div class="callout" style="margin:0;">
    <div class="callout-title">Cross-Platform Blended CPM</div>
    <p><strong>CPM = (Fee Cr &times; 10,000) &divide; Total Quality Impr (M)</strong></p>
    <p style="margin-bottom:0;">Portfolio weighted Blended CPM = <strong>₹{pt['weighted_blended_cpm_inr']:.1f}</strong> per 1,000 quality impressions.</p>
  </div>
  <div class="callout amber" style="margin:0;">
    <div class="callout-title">Cost Per Engagement (CPE)</div>
    <p><strong>CPE = (Fee Cr &times; 10,000) &divide; Social Engagements (k)</strong></p>
    <p style="margin-bottom:0;">Portfolio weighted CPE = <strong>₹{pt['weighted_cpe_inr']:.1f}</strong> (drops to <strong>₹10.8</strong> on Digital Content).</p>
  </div>
</div>

<!-- ==================== SECTION 4: FINDINGS & CHARTS ==================== -->
<h2 class="sec-title">4. Verified Findings, Asset Benchmarks &amp; Statistical Validation</h2>

<table>
  <thead>
    <tr>
      <th>Asset Tier</th>
      <th class="num">Deals</th>
      <th class="num">Avg Fee (Cr)</th>
      <th class="num">Avg EMV (Cr)</th>
      <th class="num">Avg QI</th>
      <th class="num">Avg ROI</th>
      <th class="num">Blended CPM</th>
      <th class="num">Avg CPE</th>
    </tr>
  </thead>
  <tbody>
    {asset_rows_html}
  </tbody>
</table>

<div class="chart-wrap">
  <img src="{chart1_uri}" alt="ROI and Blended CPM by Asset Tier" style="max-height: 225px;" />
  <div class="chart-cap">Figure 1: Digital &amp; Social Branded Content (4.02x ROI, ₹63 CPM) and Lead Arm Sleeves (1.88x) deliver top efficiency.</div>
</div>

<div class="grid-2">
  <div>
    <h3 class="sub-title">Top 5 High-ROI Bargains</h3>
    <table>
      <thead><tr><th>Sponsor</th><th>Asset</th><th class="num">Fee</th><th class="num">EMV</th><th class="num">ROI</th></tr></thead>
      <tbody>{top5_html}</tbody>
    </table>
  </div>
  <div>
    <h3 class="sub-title">Bottom 5 Overpriced / Under-Leveraged</h3>
    <table>
      <thead><tr><th>Sponsor</th><th>Asset</th><th class="num">Fee</th><th class="num">EMV</th><th class="num">ROI</th></tr></thead>
      <tbody>{bot5_html}</tbody>
    </table>
  </div>
</div>

<div class="chart-wrap">
  <img src="{chart2_uri}" alt="Sponsor Value Matrix" style="max-height: 245px;" />
  <div class="chart-cap">Figure 2: Annual Fee vs. Delivered EMV (bubble size = Purchase Intent Lift %). Clear separation above 2.0x vs. below 1.0x.</div>
</div>

<div class="page-break"></div>
<h3 class="sub-title">Statistical Hypothesis Testing (SciPy &amp; SQLite Verified)</h3>
<div class="grid-2">
  <div class="callout emerald" style="margin:0;">
    <div class="callout-title">1. Playoff Match EMV Uplift (+{po['uplift_pct']:.1f}%)</div>
    <p>Mean single-match sponsor EMV doubles from <strong>₹{po['league_mean_cr']:.2f} Cr</strong> (70 League games) to <strong>₹{po['playoff_mean_cr']:.2f} Cr</strong> (4 Playoff games).</p>
    <p style="margin-bottom:0;">Welch <em>t</em> = {po['welch_t_stat']:.3f} (<strong><em>p</em> = {po['welch_p_value']}</strong>) &bull; Mann-Whitney <strong><em>p</em> = {po['mann_whitney_p_value']}</strong>.</p>
  </div>
  <div class="callout" style="margin:0;">
    <div class="callout-title">2. Digital Bundling Multiplier ({bd['bundled_mean_roi']:.2f}x vs. {bd['unbundled_mean_roi']:.2f}x)</div>
    <p>Digital-bundled deals (n=14) outperform unbundled kits (n=14) on ROI (<em>t</em> = {bd['roi_welch_t_stat']:.3f}, <strong><em>p</em> = {bd['roi_p_value']}</strong>) and Purchase Intent Lift (<strong>{bd['bundled_mean_intent_lift_pct']:.1f}% vs. {bd['unbundled_mean_intent_lift_pct']:.1f}%</strong>, <strong><em>p</em> = {bd['intent_p_value']}</strong>).</p>
    <p style="margin-bottom:0;">Weighted CPE drops 80% from ₹217.6 (unbundled) to ₹44.0 (bundled).</p>
  </div>
</div>

<div class="chart-wrap">
  <img src="{chart5_uri}" alt="Playoff Uplift and Digital Bundling" style="max-height: 210px;" />
  <div class="chart-cap">Figure 3: Knockout leverage (+118.2% EMV/match) and digital co-rights (2.24x vs 1.32x ROI) are statistically significant catalysts.</div>
</div>

<div class="grid-2">
  <div class="chart-wrap">
    <img src="{chart4_uri}" alt="Franchise Yield" style="max-height: 195px;" />
    <div class="chart-cap">Figure 4: Challenger playoff teams (SRH 3.04x, RR 2.38x, KKR 2.27x) out-yield non-playoff Mega-Brands (MI 1.09x, CSK 0.98x).</div>
  </div>
  <div class="chart-wrap">
    <img src="{chart6_uri}" alt="Category Saturation" style="max-height: 195px;" />
    <div class="chart-cap">Figure 5: Crowded categories (Fantasy/Fintech/Auto) show negative recall correlation (r = {cs['pearson_r']:.3f}) vs. FMCG &amp; Consumer Tech.</div>
  </div>
</div>

<!-- ==================== SECTION 5: COMMERCIAL RECOMMENDATIONS ==================== -->
<h2 class="sec-title">5. Commercial Strategy Playbooks</h2>
<div class="grid-2">
  <div class="callout emerald" style="margin:0;">
    <div class="callout-title">For Brand Sponsors (Buy-Side Strategy)</div>
    <ul style="margin-bottom:0;">
      <li><strong>Reallocate Kit Budget:</strong> Shift 20&ndash;25% of standalone Boundary LED and overpriced Jersey Back spend into <strong>Lead Arm Sleeve + Digital Content bundles</strong> on Challenger Contenders.</li>
      <li><strong>80/20 Playoff Escalators:</strong> Pay 80% base fee for 14 league matches + 20% bonus only if the franchise reaches the playoffs—protecting downside against 0.98x&ndash;1.09x mega-fee risk.</li>
      <li><strong>Mandate Digital Exclusivity:</strong> Attach player reels and OTT mid-roll co-branding to lift Purchase Intent by +2.6 percentage points and cut CPE by 80%.</li>
    </ul>
  </div>
  <div class="callout navy" style="margin:0;">
    <div class="callout-title">For IPL Rights Holders (Sell-Side Strategy)</div>
    <ul style="margin-bottom:0;">
      <li><strong>Monetize Challenger Yield:</strong> Franchises delivering 2.2x&ndash;3.0x yield at ₹52&ndash;₹60 CPM (SRH, RR, KKR) can justify 15&ndash;20% renewal rate hikes using QI scorecards.</li>
      <li><strong>Curb Boundary LED Clutter:</strong> Cut simultaneous perimeter clutter from 5+ brands to 2&ndash;3 high-contrast dynamic slots to raise QI from 18 to 30+ and lift sellable ROI above 1.4x.</li>
      <li><strong>Productize Kit + OTT IP Bundles:</strong> Never sell physical patches standalone; bundle 6&ndash;8 branded digital series episodes to boost ACV and multi-year retention.</li>
    </ul>
  </div>
</div>

<!-- ==================== SECTION 6: INTERVIEW Q&A ==================== -->
<h2 class="sec-title">6. 15 High-Probability Interview Questions &amp; Model Answers</h2>

<h3 class="sub-title">A. Nielsen Sports Domain &amp; Valuation Methodology</h3>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Domain</span>Q1. Is this real proprietary IPL/Nielsen data or simulated data?</div>
  <div class="qa-a"><strong>Answer:</strong> Because franchise rights fees and Nielsen computer-vision exposure logs are confidential, I built a calibrated synthetic benchmark dataset modeled on publicly reported IPL commercial ranges (e.g., ₹25&ndash;65 Cr principal kit deals, ~40&ndash;95M OTT/TV match reach). Every number reconciles identically across Python, SQLite, Excel, PowerPoint, and the web dashboard to showcase full-stack consulting architecture without breaching NDAs.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Methodology</span>Q2. Why did you build a Quality Index instead of valuing raw screen-time seconds directly?</div>
  <div class="qa-a"><strong>Answer:</strong> Raw seconds treat all exposures equally, which misleads sponsors. A tiny Boundary LED logo shared with 5 competitors during a dead-ball graphic has far lower viewer recall than a clean Principal Jersey Front during a live final-over chase. My Quality Index discounts raw duration by placement prominence, clarity, clutter (<code>1 / (1 + 0.12*(clutter-1))</code>), live-play share, and match leverage—mirroring Nielsen Sports QI methodology.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Methodology</span>Q3. How did you value TV, OTT, and Social differently in EMV?</div>
  <div class="qa-a"><strong>Answer:</strong> Each channel uses its native buying currency: Linear TV is priced off a ₹24.5 Lakh per 30-second spot benchmark scaled to 35M match reach; OTT Digital is priced at a ₹210 CTV/streaming CPM on quality-weighted impressions; and Social Earned media is priced at an ₹18 Cost Per Engagement (CPE) benchmark. Summing all three prevents under-counting digital-first deals like Ather Energy (4.71x ROI).</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Insight</span>Q4. Why did Boundary LED Perimeter average only 0.91x ROI despite high raw TV seconds?</div>
  <div class="qa-a"><strong>Answer:</strong> Boundary LED averaged ~330 raw seconds per match, but an average clutter count of 5.4 simultaneous brands and lower visual clarity (0.64) compressed its Quality Index to 18.4 (vs. 80.0 for Jersey Front). As a result, its effective Blended CPM jumped to ₹131.9 and Aided Recall lagged at 38.2%.</div>
</div>

<h3 class="sub-title">B. Commercial Strategy &amp; Client Negotiation</h3>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Strategy</span>Q5. If you advised an overpriced sponsor like TVS Eurogrip (0.92x) or Etihad (0.87x), what would you tell them?</div>
  <div class="qa-a"><strong>Answer:</strong> First, use the Excel <code>Scenario_Calculator</code> to show their breakeven fee at a 1.75x hurdle (~₹30.6 Cr for TVS Eurogrip vs. ₹58 Cr paid). Rather than demanding a harsh flat fee cut, I would recommend either (a) restructuring to an 80/20 playoff-indexed fee, or (b) keeping spend steady while requiring bundled OTT/Social player-access IP—which in our data boosts ROI from ~1.32x to 2.24x.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Strategy</span>Q6. Why do Challenger Contenders (SRH, RR, KKR) out-yield Legacy Mega-Brands (MI, CSK)?</div>
  <div class="qa-a"><strong>Answer:</strong> Legacy Mega-Brands price in massive historical fanbase premiums (₹97.5&ndash;98.0 Cr total team fees), so when they miss the playoffs, sponsors absorb high Blended CPM (₹133&ndash;135) and compressed yield (0.98x&ndash;1.09x). Challenger Contenders charge 45&ndash;55% lower fees while capturing 1&ndash;3 high-reach playoff games (+118.2% EMV/match), yielding 2.27x&ndash;3.04x ROI.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Rights Holder</span>Q7. How can an underpriced franchise like SRH (3.04x) justify a 15&ndash;20% fee increase at renewal?</div>
  <div class="qa-a"><strong>Answer:</strong> By presenting verified cross-platform EMV &amp; CPM benchmarks showing sponsors currently pay only ₹52.3 Blended CPM on SRH versus ₹86.5 league average and ₹133+ on legacy teams. Even after a 20% fee step-up, SRH sponsors would still clear ~2.5x ROI—well above the 1.75x fair-value benchmark.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Strategy</span>Q8. Why does category saturation matter when pitching new sponsors?</div>
  <div class="qa-a"><strong>Answer:</strong> Fantasy Gaming (27.2% of total spend) and Fintech/Auto (5 brands each) create heavy mental clutter across teams, showing a negative correlation with Aided Recall (<em>r</em> = -0.209). Under-penetrated categories like FMCG (60.7% recall) and Consumer Tech (60.0% recall) achieve stronger brand lift and 2.3x&ndash;2.7x ROI—making them prime white-space targets for franchise sales teams.</div>
</div>

<h3 class="sub-title">C. Data Analytics, SQL &amp; Statistical Rigor</h3>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Statistics</span>Q9. Why did you run both Welch's t-test and Mann-Whitney U on Playoff Uplift?</div>
  <div class="qa-a"><strong>Answer:</strong> Single-match EMV is right-skewed and sample sizes are unequal (70 League matches vs. 4 Playoff matches, or 396 vs. 20 match-sponsor observations). Welch's <em>t</em>-test handles unequal variances (<em>p</em> = 0.00061), while Mann-Whitney U validates the shift non-parametrically without assuming normality (<em>p</em> = 4.09&times;10<sup>-6</sup>). Reporting both makes the recommendation bulletproof for technical stakeholders.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">SQL &amp; Data</span>Q10. How did you ensure SQL, Python, Excel, and the Web Dashboard never drifted out of sync?</div>
  <div class="qa-a"><strong>Answer:</strong> All Valuation Rate Card constants live in one shared <code>config.py</code> and an explicit <code>Valuation_Methodology</code> sheet in Excel. SQLite views (<code>v_match_exposure_valuation</code> and <code>v_sponsor_valuation_summary</code>) mirror the exact Python equations, and both Excel and the HTML dashboard consume the verified processed outputs—reconciling Portfolio ROI to 1.52x and EMV to ₹920.7 Cr across every tool.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Measurement</span>Q11. On a real Nielsen engagement, how would you isolate true Purchase Intent Lift from baseline brand size?</div>
  <div class="qa-a"><strong>Answer:</strong> I would use a matched exposed-vs.-unexposed control design: survey IPL viewers (verified by match viewership/platform exposure) alongside demographically matched non-viewers, then run Difference-in-Differences (pre-season vs. post-season) or propensity-score weighting so big brands don't get credit for pre-existing awareness.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Engineering</span>Q12. What SQL window/CTE patterns did you use in your analytical queries?</div>
  <div class="qa-a"><strong>Answer:</strong> I used multi-stage CTEs in <code>01_schema_and_views.sql</code> to compute match-level Quality Index and platform EMVs before rolling up to sponsor and franchise views, plus <code>CROSS JOIN</code> league totals in <code>02_nielsen_kpi_queries.sql</code> to compute Share-of-Voice (% of spend vs. % of EMV) by category.</div>
</div>

<h3 class="sub-title">D. Consulting Execution, Excel/PPT &amp; Project Management</h3>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Excel</span>Q13. What makes your Excel workbook consulting-grade rather than a flat data dump?</div>
  <div class="qa-a"><strong>Answer:</strong> Every KPI on <code>Executive_Summary</code>, <code>Asset_Tier_Benchmarks</code>, and <code>Franchise_Valuation</code> is driven by live <code>SUMIFS</code>, <code>AVERAGEIFS</code>, and <code>COUNTIF</code> formulas referencing <code>Sponsor_Scorecard</code>. Most importantly, the <code>Scenario_Calculator</code> uses <code>Data Validation</code> dropdowns, <code>INDEX/MATCH</code>, and a 2-way ROI sensitivity matrix with conditional formatting so a consultant can model fee negotiations live in a client meeting.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Storylining</span>Q14. Why use Action Titles and SCR framing in the PowerPoint deck?</div>
  <div class="qa-a"><strong>Answer:</strong> Senior client executives scan slide titles first. Instead of generic labels like <em>"Asset Tier Analysis"</em>, every slide states the commercial takeaway (e.g., <em>"Digital Branded Content (4.02x ROI) &amp; Lead Arm Sleeves (1.88x) Outperform Cluttered Boundary LED (0.91x)"</em>) supported immediately by the visual evidence and "so-what" callouts.</div>
</div>

<div class="qa-card">
  <div class="qa-q"><span class="qa-tag">Delivery</span>Q15. How would you manage this as a real 90-day consulting project using Monday.com?</div>
  <div class="qa-a"><strong>Answer:</strong> I'd split delivery into three tracked workstreams in Monday.com: <em>Pre-Season (Days 1&ndash;30)</em> for rate-card benchmarking and category white-space pitching; <em>In-Season (Days 31&ndash;75)</em> with automated weekly match-exposure QA and mid-season QBR alerts for under-pacing sponsors; and <em>Post-Season (Days 76&ndash;90)</em> combining EMV wrap reports with Fan Brand Lift survey readouts ahead of renewal windows.</div>
</div>

</body>
</html>
"""


def main() -> None:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    sponsor_df = pd.read_csv(DATA_PROCESSED_DIR / "sponsor_valuation_summary.csv")
    asset_df = pd.read_csv(DATA_PROCESSED_DIR / "asset_tier_summary.csv")
    franchise_df = pd.read_csv(DATA_PROCESSED_DIR / "franchise_valuation_summary.csv")
    stats = json.loads((DATA_PROCESSED_DIR / "statistical_tests.json").read_text(encoding="utf-8"))

    html_str = build_html(sponsor_df, asset_df, franchise_df, stats)
    tmp_html = Path("/tmp/ipl_project_guide.html")
    tmp_html.write_text(html_str, encoding="utf-8")

    pdf_out = DELIVERABLES_DIR / "IPL_Sponsorship_Project_Guide_and_Interview_Prep.pdf"
    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

    cmd = [
        chrome_bin,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome_pdf_profile",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_out}",
        tmp_html.as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not pdf_out.exists():
        raise RuntimeError(f"Chrome PDF export failed ({proc.returncode}): {proc.stderr}")

    print(f"Saved detailed PDF guide to {pdf_out} ({pdf_out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
