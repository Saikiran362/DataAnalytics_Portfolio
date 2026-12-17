"""Build the comprehensive Technical Documentation & Interview Prep PDF:
deliverables/Telecom_ISP_Project_Documentation_and_Interview_Guide.pdf
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from src.config import CHARTS_DIR, DATA_PROCESSED_DIR, DELIVERABLES_DIR


def build_pdf_doc() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    k = s["kpis"]
    bc = s["business_case"]
    rc1 = s["rc1_provisioning"]
    rc2 = s["rc2_nodes_and_credits"]
    rc3 = s["rc3_repeat_tickets"]

    audit_rows = "\n".join(
        f"<tr><td><strong>{r['table']}</strong></td><td>{r['rule']}</td><td class='num'>{r['rows_affected']:,}</td><td>{r['action']}</td></tr>"
        for r in s["data_quality"]
    )
    sol_rows = "\n".join(
        f"<tr><td><strong>{x['name']}</strong></td><td class='num'>${x['capex_usd']:,.0f}</td><td class='num'>${x['opex_annual_usd']:,.0f}</td><td class='num'><strong>${x['net_annual_benefit_usd']:,.0f}</strong></td><td class='num'>{x['payback_months']} mo</td><td class='num'><strong>+${x['three_yr_net_value_usd']:,.0f}</strong></td><td class='num'><strong>{x['three_yr_roi_pct']}%</strong></td></tr>"
        for x in bc["solutions"]
    )
    top8_rows = "\n".join(
        f"<tr><td>#{n['downtime_rank']}</td><td><strong>{n['node_name']}</strong></td><td>{n['circle']}</td><td>{n['hardware_gen']}</td><td class='num'>{n['capacity_util_pct']}%</td><td class='num'>{n['downtime_hrs']}h</td><td class='num'>{n['sla_breaches']}</td><td class='num'>{n['churn_pct']}%</td><td class='num'>${n['total_credits_usd']:,.0f}</td></tr>"
        for n in rc2["top15_nodes"][:8]
    )

    c1_uri = (CHARTS_DIR / "01_rc1_provisioning_sync_defect.png").resolve().as_uri()
    c2_uri = (CHARTS_DIR / "02_rc2_node_sla_pareto.png").resolve().as_uri()
    c3_uri = (CHARTS_DIR / "03_rc3_repeat_ticket_churn_and_reasons.png").resolve().as_uri()
    c4_uri = (CHARTS_DIR / "04_business_case_roi_bridge.png").resolve().as_uri()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  @page {{ size: A4; margin: 16mm 15mm; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #0f172a; font-size: 10.2pt; line-height: 1.48; }}
  .cover {{ background: #0f172a; color: #fff; padding: 28px 26px; border-radius: 10px; border-bottom: 5px solid #009845; margin-bottom: 18px; }}
  .cover .kicker {{ color: #86efac; font-size: 9pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; }}
  .cover h1 {{ font-size: 20pt; margin: 8px 0 6px; }}
  .cover p {{ color: #cbd5e1; font-size: 10pt; margin: 0; }}
  h2 {{ color: #0f172a; border-left: 4px solid #009845; padding-left: 10px; font-size: 13pt; margin: 18px 0 8px; page-break-after: avoid; }}
  h3 {{ color: #1d4ed8; font-size: 10.8pt; margin: 12px 0 5px; page-break-after: avoid; }}
  p, li {{ color: #334155; }}
  .kpi-strip {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 12px 0; }}
  .kpi-box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-top: 3px solid #009845; border-radius: 6px; padding: 8px 10px; }}
  .kpi-box .lbl {{ font-size: 7.5pt; color: #64748b; text-transform: uppercase; font-weight: 700; }}
  .kpi-box .val {{ font-size: 13pt; font-weight: 800; color: #0f172a; margin-top: 2px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; margin: 8px 0 12px; page-break-inside: avoid; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 7px; text-align: left; }}
  th {{ background: #1e3a8a; color: #fff; font-size: 8.2pt; text-transform: uppercase; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  pre {{ background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px 10px; font-size: 8.2pt; overflow-x: auto; page-break-inside: avoid; }}
  .callout {{ background: #ecfdf5; border-left: 4px solid #009845; padding: 8px 12px; border-radius: 0 6px 6px 0; margin: 10px 0; font-size: 9.5pt; }}
  .chart {{ width: 100%; border: 1px solid #e2e8f0; border-radius: 6px; margin: 8px 0 12px; page-break-inside: avoid; }}
  .qa {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px 11px; margin-bottom: 8px; page-break-inside: avoid; }}
  .qa strong {{ color: #0f172a; }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div class="kicker">Project Documentation, Systems Architecture &amp; Interview Guide</div>
  <h1>Telecom / ISP Billing Leakage, Network SLA &amp; Churn Root-Cause Analytics</h1>
  <p>End-to-End Business, Financial &amp; Operations Systems Case Study &bull; SQLite (Complex Joins, RANK, ROW_NUMBER, LAG) &bull; QlikView / Qlik Sense Associative BI &bull; 3-Year Business Case ROI</p>
</div>

<div class="kpi-strip">
  <div class="kpi-box"><div class="lbl">Clean Subscribers</div><div class="val">{k['clean_subscribers']:,}</div></div>
  <div class="kpi-box"><div class="lbl">Active ARR / Churn</div><div class="val">${k['active_arr_usd']/1e6:.2f}M / {k['overall_churn_pct']}%</div></div>
  <div class="kpi-box"><div class="lbl">Churned ARR Lost</div><div class="val">${k['churned_arr_lost_usd']/1e6:.2f}M</div></div>
  <div class="kpi-box"><div class="lbl">3-Yr Business Case ROI</div><div class="val">{bc['three_yr_roi_pct']}% ({bc['blended_payback_months']}m)</div></div>
</div>

<h2>1. Project Scope &amp; Business Objectives</h2>
<p>This project models the core responsibilities of a <strong>Business, Financial &amp; Operations Systems Data Analyst</strong> in a <strong>Telecom / ISP</strong> enterprise. Rather than building standalone descriptive charts, the project integrates four operational &amp; financial systems (Order Management, Network Operations/SNMP, CRM Support, and Billing/Collections) to identify <strong>probable root causes of revenue leakage and subscriber churn</strong>, quantify financial exposure, and deliver a <strong>3-Year Business Case</strong> plus a <strong>QlikView / Qlik Sense Associative Reporting Solution</strong>.</p>

<h2>2. Data Architecture, Star Schema &amp; Quality Audit</h2>
<p>Six relational tables capture 6 months of fiber broadband &amp; enterprise connectivity operations (Jan–Jun 2025 orders; billing &amp; churn observed through Jul 31, 2025):</p>
<ul>
  <li><strong>Dimensions:</strong> <code>dim_plans</code> (5 Consumer/SME/Enterprise plans, $39–$499 ARPU) &amp; <code>dim_nodes</code> (48 Fiber OLT nodes across 6 regional Telecom Circles).</li>
  <li><strong>Hub &amp; Facts:</strong> <code>subscribers</code> (12,000 clean accounts), <code>network_incidents</code> (2,443 outages), <code>support_tickets</code> (5,774 CRM tickets), and <code>billing_ledger</code> (51,234 monthly invoices).</li>
</ul>
<table>
  <thead><tr><th>Table</th><th>Data Hygiene Rule</th><th class="num">Rows Affected</th><th>Action</th></tr></thead>
  <tbody>{audit_rows}</tbody>
</table>

<div class="pb"></div>
<h2>3. Root-Cause Findings &amp; Systems Solutions</h2>

<h3>Root Cause #1: Provisioning-to-Billing Sync Defect (&gt;72h Delays)</h3>
<p><strong>Probable Cause:</strong> The Order Management System (OMS) triggers the Billing Engine at <code>order_date</code> instead of the physical <code>ONT_Provisioned</code> event (<code>activation_date</code>). Among 2,633 delayed installs (&gt;72h), 89.06% suffered premature billing overcharges ($16.25 avg), causing billing disputes to surge <strong>{rc1['dispute_test']['ratio']}x</strong> ({rc1['dispute_test']['p_base']}% &rarr; {rc1['dispute_test']['p_target']}%, z={rc1['dispute_test']['z_stat']}) and churn to jump <strong>{rc1['churn_test']['ratio']}x</strong> ({rc1['churn_test']['p_base']}% &rarr; {rc1['churn_test']['p_target']}%, $488,244 lost ARR).</p>
<p><strong>Proposed Solution:</strong> Update OMS-to-Billing webhook to start billing strictly upon <code>ONT_Provisioned</code> ($85K CapEx &rarr; $278.7K/yr net benefit, <strong>3.7-month payback</strong>).</p>
<img class="chart" src="{c1_uri}" />

<h3>Root Cause #2: Congested Legacy Nodes &amp; Unlinked CRM/Billing Credit Leakage</h3>
<p><strong>Probable Cause:</strong> Using SQL <code>RANK()</code> across 48 nodes, just <strong>8 Legacy-GPON-v1 hotspot nodes (16.7%)</strong> drive <strong>{rc2['top8_downtime_share_pct']}% of total network downtime</strong> and <strong>100% of SLA + duplicate credit notes</strong>. Because CRM and Billing lack real-time validation, agents issue manual credits on top of automated SLA credits, leaking <strong>${k['duplicate_credit_leak_6mo_usd']:,.2f}</strong> in 6 months.</p>
<table>
  <thead><tr><th>Rank</th><th>Node</th><th>Circle</th><th>Hardware</th><th class="num">Util %</th><th class="num">Downtime</th><th class="num">SLA Breaches</th><th class="num">Churn %</th><th class="num">Total Credits</th></tr></thead>
  <tbody>{top8_rows}</tbody>
</table>
<img class="chart" src="{c2_uri}" />

<div class="pb"></div>
<h3>Root Cause #3: Repeat P1/P2 Ticket Velocity (&le;30 Days) &amp; Silent Churn</h3>
<p><strong>Probable Cause:</strong> Subscribers experiencing 2+ P1/P2 tickets within a 30-day rolling window (isolated via SQL <code>LAG()</code>) churn at <strong>{rc3['churn_test']['p_target']}%</strong> vs. <strong>{rc3['churn_test']['p_base']}%</strong> baseline (<strong>{rc3['churn_test']['ratio']}x</strong>, z={rc3['churn_test']['z_stat']}). SME Dedicated ($179 ARPU) and Enterprise DIA ($499 ARPU) lose $520K ARR combined.</p>
<img class="chart" src="{c3_uri}" />

<h2>4. 3-Year Business Case &amp; Financial ROI Summary</h2>
<table>
  <thead><tr><th>Proposed System / Process Solution</th><th class="num">1-Time CapEx</th><th class="num">Annual OpEx</th><th class="num">Net Annual Benefit</th><th class="num">Payback</th><th class="num">3-Yr Net Value</th><th class="num">3-Yr ROI</th></tr></thead>
  <tbody>
    {sol_rows}
    <tr style="background:#ecfdf5;"><td><strong>Total Blended Program</strong></td><td class="num"><strong>${bc['total_capex_usd']:,.0f}</strong></td><td class="num"><strong>${bc['total_annual_opex_usd']:,.0f}</strong></td><td class="num"><strong>${bc['total_net_annual_benefit_usd']:,.0f}</strong></td><td class="num"><strong>{bc['blended_payback_months']} mo</strong></td><td class="num"><strong>+${bc['three_yr_net_value_usd']:,.0f}</strong></td><td class="num"><strong>{bc['three_yr_roi_pct']}%</strong></td></tr>
  </tbody>
</table>
<img class="chart" src="{c4_uri}" />

<div class="pb"></div>
<h2>5. SQL &amp; Qlik Ecosystem Technical Implementation</h2>
<h3>Key SQL Patterns Demonstrated (<code>sql/01_schema_and_cleaning.sql</code> &amp; <code>02_telecom_rca_queries.sql</code>)</h3>
<ul>
  <li><strong>6-Table Multi-Join Scorecard (Q1):</strong> Joins <code>subscribers</code>, <code>dim_plans</code>, <code>dim_nodes</code>, aggregated <code>support_tickets</code>, <code>billing_ledger</code>, and <code>network_incidents</code>.</li>
  <li><strong><code>RANK()</code> &amp; <code>DENSE_RANK()</code> (Q3):</strong> Ranks all 48 nodes globally and within each Telecom Circle by downtime hours to target CapEx upgrades.</li>
  <li><strong><code>LAG()</code> Rolling 30-Day Velocity (Q5) &amp; MoM Delta (Q8):</strong> Detects repeat P1/P2 tickets within 30 days and tracks Month-over-Month net collected revenue.</li>
  <li><strong><code>ROW_NUMBER()</code> Deduplication &amp; Last-Touch Pre-Churn Ticket (Q6):</strong> Deduplicates webhook/billing retries and isolates the final ticket before cancellation.</li>
</ul>

<h3>QlikView / Qlik Sense Associative Architecture (<code>qlik/01_qlik_load_script.qvs</code>)</h3>
<pre>Subscribers (%SubscriberKey, %PlanKey, %NodeKey, %DateKey)
  ├── Dim_Plans (%PlanKey)
  ├── Dim_Nodes (%NodeKey)   &lt;-- Telecom_Circle anchored ONLY here (zero circular loops!)
  ├── Master_Calendar (%DateKey)
  ├── Billing_Ledger (%SubscriberKey, AutoNumber composite key)
  ├── Support_Tickets (%SubscriberKey)
  └── Network_Incidents (%NodeKey)</pre>
<p><strong>Sample Set Analysis Expression:</strong> <code>Count({{&lt;Provisioning_Bucket={{'Delayed (&gt;72h)'}}, Is_Churned_Flag={{1}}&gt;}} DISTINCT %SubscriberKey) / Count({{&lt;Provisioning_Bucket={{'Delayed (&gt;72h)'}}&gt;}} DISTINCT %SubscriberKey)</code></p>

<h2>6. Interview Q&amp;A Playbook (Tailored to Telecom SQL + Qlik Roles)</h2>
<div class="qa"><strong>Q1. Walk me through a systems issue you diagnosed from raw data to financial business case.</strong><br/>In our 12,000-subscriber ISP dataset, I joined OMS, CRM, and Billing tables and found billing started at <code>order_date</code> instead of <code>ONT_Provisioned</code>. On &gt;72h delayed installs (21.9% of orders), disputes jumped 5.47x (9.8% to 53.8%) and churn doubled (7.6% to 16.8%). Fixing the API trigger costs $85K and returns $278.7K/yr net (3.7-month payback).</div>
<div class="qa"><strong>Q2. How do you avoid synthetic keys and circular references in QlikView / Qlik Sense?</strong><br/>I standardize foreign keys (<code>%SubscriberKey</code>, <code>%NodeKey</code>, <code>%PlanKey</code>), keep shared attributes like <code>Telecom_Circle</code> exclusively in <code>Dim_Nodes</code> (removing duplicates from fact tables), use <code>Mapping Load</code> + <code>ApplyMap</code> for lookups, and anchor a single <code>Master_Calendar</code> on <code>%DateKey</code>.</div>
<div class="qa"><strong>Q3. Difference between <code>ROW_NUMBER()</code>, <code>RANK()</code>, and <code>DENSE_RANK()</code>—and how did you use each?</strong><br/><code>ROW_NUMBER()</code> assigns unique sequential integers even on ties—I used it to deduplicate payment retries and pull each churned subscriber's single latest ticket (<code>rn=1</code>). <code>RANK()</code> leaves gaps on ties, while <code>DENSE_RANK()</code> assigns consecutive ranks without gaps—used to rank worst OLT nodes per circle.</div>
<div class="qa"><strong>Q4. Explain Qlik Set Analysis and why it matters for executive reports.</strong><br/>Set Analysis (e.g., <code>Sum({{&lt;Payment_Status={{'Paid'}}&gt;}} Net_Collected_USD)</code>) evaluates an aggregate over a defined subset independent of or modified against current user selections, using dollar-sign expansion (<code>$(=Max(MonthID)-1)</code>) for dynamic MoM comparisons.</div>
<div class="qa"><strong>Q5. How did you detect duplicate credit leakage between CRM and Billing?</strong><br/>I aggregated CRM <code>agent_credit_issued_usd</code> by <code>subscriber_id</code> + <code>strftime('%Y-%m', created_at)</code> and joined it to monthly <code>billing_ledger</code> SLA auto-credits, exposing $19,182 in 6-month overlapping duplicate credits concentrated 100% on the Top 8 hotspot nodes.</div>
<div class="qa"><strong>Q6. How do you handle stakeholder pushback when CapEx is constrained?</strong><br/>By sequencing initiatives by payback: deploy the $85K Billing Sync fix first (3.7-month payback, $278.7K/yr net) and Qlik Early-Warning queue ($45K), using Year-1 savings to self-fund the $240K Top-8 Node hardware upgrade.</div>
</body>
</html>
"""
    tmp_html = Path("/tmp/telecom_project_doc.html")
    tmp_html.write_text(html, encoding="utf-8")

    pdf_out = DELIVERABLES_DIR / "Telecom_ISP_Project_Documentation_and_Interview_Guide.pdf"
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

    print(f"Saved Detailed PDF Documentation -> {pdf_out} ({pdf_out.stat().st_size:,} bytes)")
    return pdf_out


if __name__ == "__main__":
    build_pdf_doc()
