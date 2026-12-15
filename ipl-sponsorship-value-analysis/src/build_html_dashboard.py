"""Build a self-contained, zero-CDN interactive HTML Recruiter Dashboard:
dashboard/index.html
"""

from __future__ import annotations

import json
import pandas as pd

from src.config import DASHBOARD_DIR, DATA_PROCESSED_DIR


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>IPL Sponsorship Value Analysis — Nielsen Sports Consulting Dashboard</title>
  <style>
    :root {
      --navy: #0B1F3A;
      --deep-blue: #143A66;
      --teal: #008B8B;
      --emerald: #10B981;
      --emerald-bg: #D1FAE5;
      --emerald-fg: #065F46;
      --amber: #D97706;
      --amber-bg: #FEF3C7;
      --amber-fg: #92400E;
      --coral: #E11D48;
      --coral-bg: #FFE4E6;
      --coral-fg: #9F1239;
      --bg: #F1F5F9;
      --card: #FFFFFF;
      --text: #0F172A;
      --muted: #475569;
      --border: #CBD5E1;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }
    header {
      background: linear-gradient(135deg, var(--navy) 0%, var(--deep-blue) 100%);
      color: #fff;
      padding: 22px 28px;
      border-bottom: 4px solid var(--teal);
    }
    .header-inner {
      max-width: 1380px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    header h1 { font-size: 1.45rem; font-weight: 700; letter-spacing: -0.01em; }
    header p { font-size: 0.88rem; color: #CBD5E1; margin-top: 4px; }
    .badge-row { display: flex; gap: 8px; flex-wrap: wrap; }
    .hdr-pill {
      background: rgba(255,255,255,0.12);
      border: 1px solid rgba(255,255,255,0.24);
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      color: #E2E8F0;
    }
    main { max-width: 1380px; margin: 20px auto 40px; padding: 0 20px; }
    .filter-bar {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 18px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      align-items: end;
      box-shadow: 0 1px 3px rgba(15,23,42,0.06);
      margin-bottom: 18px;
    }
    .filter-group label {
      display: block;
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 4px;
      letter-spacing: 0.03em;
    }
    .filter-group select, .filter-group input {
      width: 100%;
      padding: 7px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 0.86rem;
      background: #fff;
      color: var(--text);
    }
    .btn-reset {
      background: var(--navy);
      color: #fff;
      border: none;
      border-radius: 6px;
      padding: 8px 14px;
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-reset:hover { background: var(--teal); }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 3px solid var(--teal);
      border-radius: 10px;
      padding: 14px 16px;
      box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    }
    .kpi-label {
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
      letter-spacing: 0.03em;
    }
    .kpi-value { font-size: 1.55rem; font-weight: 800; color: var(--navy); margin-top: 4px; }
    .kpi-sub { font-size: 0.78rem; color: var(--muted); margin-top: 2px; }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(490px, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }
    .panel {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    }
    .panel-title {
      font-size: 0.98rem;
      font-weight: 700;
      color: var(--navy);
      margin-bottom: 4px;
    }
    .panel-sub { font-size: 0.8rem; color: var(--muted); margin-bottom: 12px; }
    svg.chart { width: 100%; height: auto; display: block; overflow: visible; }
    .sim-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      align-items: start;
    }
    @media (max-width: 820px) { .sim-grid, .grid-2 { grid-template-columns: 1fr; } }
    .slider-row { margin-bottom: 12px; }
    .slider-row label {
      display: flex;
      justify-content: space-between;
      font-size: 0.83rem;
      font-weight: 600;
      color: var(--navy);
      margin-bottom: 3px;
    }
    .slider-row input[type="range"] { width: 100%; accent-color: var(--teal); }
    .sim-outputs {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .sim-box {
      background: #F8FAFC;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
    }
    .sim-box .lbl { font-size: 0.72rem; font-weight: 700; color: var(--muted); text-transform: uppercase; }
    .sim-box .val { font-size: 1.2rem; font-weight: 800; color: var(--navy); margin-top: 2px; }
    .table-wrap { overflow-x: auto; margin-top: 10px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
    thead th {
      background: var(--navy);
      color: #fff;
      text-align: left;
      padding: 9px 10px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      user-select: none;
    }
    thead th:hover { background: var(--deep-blue); }
    tbody td {
      padding: 8px 10px;
      border-bottom: 1px solid #E2E8F0;
      white-space: nowrap;
    }
    tbody tr:nth-child(even) { background: #F8FAFC; }
    tbody tr:hover { background: #EFF6FF; }
    .num { text-align: right; font-variant-numeric: tabular-nums; }
    .pill {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 700;
    }
    .pill-green { background: var(--emerald-bg); color: var(--emerald-fg); }
    .pill-amber { background: var(--amber-bg); color: var(--amber-fg); }
    .pill-red { background: var(--coral-bg); color: var(--coral-fg); }
    .tooltip {
      position: fixed;
      pointer-events: none;
      background: rgba(11,31,58,0.95);
      color: #fff;
      padding: 8px 11px;
      border-radius: 6px;
      font-size: 0.78rem;
      line-height: 1.4;
      box-shadow: 0 6px 18px rgba(0,0,0,0.2);
      z-index: 999;
      display: none;
      max-width: 260px;
    }
    .legend { display: flex; gap: 14px; flex-wrap: wrap; font-size: 0.78rem; margin-bottom: 6px; color: var(--muted); }
    .legend span { display: inline-flex; align-items: center; gap: 5px; }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    footer {
      max-width: 1380px;
      margin: 0 auto 30px;
      padding: 0 20px;
      font-size: 0.78rem;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }
  </style>
</head>
<body>
<header>
  <div class="header-inner">
    <div>
      <h1>IPL Sponsorship Value Analysis — Nielsen Sports Consulting Explorer</h1>
      <p>Cross-Platform Equivalent Media Value (TV + OTT + Social), Quality Index (QI), Blended CPM/CPE &amp; Commercial Deal Simulator</p>
    </div>
    <div class="badge-row">
      <span class="hdr-pill">10 Franchises</span>
      <span class="hdr-pill">74 Matches (70 League + 4 Playoffs)</span>
      <span class="hdr-pill">28 Brand Contracts</span>
    </div>
  </div>
</header>

<main>
  <!-- Filters -->
  <section class="filter-bar">
    <div class="filter-group">
      <label for="fFranchise">Franchise</label>
      <select id="fFranchise"><option value="ALL">All Franchises (10)</option></select>
    </div>
    <div class="filter-group">
      <label for="fAsset">Asset Tier</label>
      <select id="fAsset"><option value="ALL">All Asset Tiers (6)</option></select>
    </div>
    <div class="filter-group">
      <label for="fCategory">Industry Category</label>
      <select id="fCategory"><option value="ALL">All Categories (8)</option></select>
    </div>
    <div class="filter-group">
      <label for="fVerdict">Deal Verdict</label>
      <select id="fVerdict">
        <option value="ALL">All Verdicts</option>
        <option value="High-ROI Bargain">High-ROI Bargain (&ge; 2.0x)</option>
        <option value="Fair Market Value">Fair Market Value (1.35x–1.99x)</option>
        <option value="Overpriced / Under-Leveraged">Overpriced (&lt; 1.35x)</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="fBundle">Digital Bundle</label>
      <select id="fBundle">
        <option value="ALL">All Deals</option>
        <option value="1">Bundled w/ Digital</option>
        <option value="0">Unbundled Physical Only</option>
      </select>
    </div>
    <div>
      <button class="btn-reset" id="btnReset">Reset Filters</button>
    </div>
  </section>

  <!-- KPI Cards -->
  <section class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Active Contracts</div>
      <div class="kpi-value" id="kpiCount">--</div>
      <div class="kpi-sub" id="kpiBargains">-- High-ROI deals</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Total Rights Spend</div>
      <div class="kpi-value" id="kpiSpend">--</div>
      <div class="kpi-sub">Annual cash commitment</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Total Delivered EMV</div>
      <div class="kpi-value" id="kpiEmv">--</div>
      <div class="kpi-sub" id="kpiSurplus">Net Surplus: --</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Portfolio ROI Multiple</div>
      <div class="kpi-value" id="kpiRoi">--</div>
      <div class="kpi-sub">EMV &divide; Sponsorship Fee</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Weighted Blended CPM</div>
      <div class="kpi-value" id="kpiCpm">--</div>
      <div class="kpi-sub">Per 1,000 quality impressions</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Weighted CPE</div>
      <div class="kpi-value" id="kpiCpe">--</div>
      <div class="kpi-sub">Cost per social engagement</div>
    </div>
  </section>

  <!-- Charts Row 1 -->
  <section class="grid-2">
    <div class="panel">
      <div class="panel-title">Sponsor Value Matrix: Annual Fee vs. Delivered EMV</div>
      <div class="panel-sub">Hover any bubble for contract details; dashed lines show 1.0x breakeven &amp; 2.0x High-ROI threshold.</div>
      <div class="legend">
        <span><i class="dot" style="background:#10B981"></i>High-ROI (&ge;2.0x)</span>
        <span><i class="dot" style="background:#D97706"></i>Fair Value (1.35–1.99x)</span>
        <span><i class="dot" style="background:#E11D48"></i>Overpriced (&lt;1.35x)</span>
      </div>
      <svg id="chartScatter" class="chart" viewBox="0 0 560 310"></svg>
    </div>

    <div class="panel">
      <div class="panel-title">Cross-Platform EMV Stack (TV vs. OTT vs. Social)</div>
      <div class="panel-sub">Top 10 filtered contracts ranked by Total Equivalent Media Value (INR Crores).</div>
      <div class="legend">
        <span><i class="dot" style="background:#0B1F3A"></i>Linear TV EMV</span>
        <span><i class="dot" style="background:#008B8B"></i>OTT Streaming EMV</span>
        <span><i class="dot" style="background:#E09F3E"></i>Social Earned EMV</span>
      </div>
      <svg id="chartStack" class="chart" viewBox="0 0 560 310"></svg>
    </div>
  </section>

  <!-- Charts Row 2 + Simulator -->
  <section class="grid-2">
    <div class="panel">
      <div class="panel-title">Asset Tier Efficiency: Average ROI Multiple</div>
      <div class="panel-sub">Shows which inventory tiers maximize media value per rupee spent (filtered portfolio).</div>
      <svg id="chartAsset" class="chart" viewBox="0 0 560 270"></svg>
    </div>

    <div class="panel">
      <div class="panel-title">Interactive What-If Deal &amp; Negotiation Simulator</div>
      <div class="panel-sub">Model fee negotiation discounts, playoff qualification upside, and OTT/Social digital bundling.</div>
      <div class="sim-grid">
        <div>
          <div class="filter-group" style="margin-bottom:12px;">
            <label for="simSponsor">Select Benchmark Contract</label>
            <select id="simSponsor"></select>
          </div>
          <div class="slider-row">
            <label><span>Fee Adjustment (%)</span><span id="lblFee">0%</span></label>
            <input type="range" id="slFee" min="-30" max="30" step="1" value="-10" />
          </div>
          <div class="slider-row">
            <label><span>Playoff Exposure Uplift (%)</span><span id="lblPlayoff">25%</span></label>
            <input type="range" id="slPlayoff" min="0" max="60" step="5" value="25" />
          </div>
          <div class="slider-row">
            <label><span>Digital Content Bundle Boost (%)</span><span id="lblBundle">35%</span></label>
            <input type="range" id="slBundle" min="0" max="80" step="5" value="35" />
          </div>
        </div>
        <div class="sim-outputs">
          <div class="sim-box"><div class="lbl">Simulated Fee</div><div class="val" id="simFee">--</div></div>
          <div class="sim-box"><div class="lbl">Simulated EMV</div><div class="val" id="simEmv">--</div></div>
          <div class="sim-box"><div class="lbl">Simulated ROI</div><div class="val" id="simRoi">--</div></div>
          <div class="sim-box"><div class="lbl">Breakeven @ 1.75x</div><div class="val" id="simFair">--</div></div>
          <div class="sim-box" style="grid-column: span 2;"><div class="lbl">Projected Deal Verdict</div><div class="val" id="simVerdict" style="font-size:1rem;">--</div></div>
        </div>
      </div>
    </div>
  </section>

  <!-- Scorecard Table -->
  <section class="panel">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:8px;">
      <div>
        <div class="panel-title">Sponsor Valuation Scorecard</div>
        <div class="panel-sub" style="margin-bottom:0;">Click any column header to sort; search by brand or franchise.</div>
      </div>
      <input type="text" id="tblSearch" placeholder="Search brand, category, or team..." style="padding:7px 12px; border:1px solid var(--border); border-radius:6px; width:250px; font-size:0.85rem;" />
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th data-col="brand_name">Brand</th>
            <th data-col="franchise_id">Team</th>
            <th data-col="category">Category</th>
            <th data-col="asset_name">Asset Tier</th>
            <th data-col="annual_fee_cr" class="num">Fee (Cr)</th>
            <th data-col="avg_quality_index" class="num">Avg QI</th>
            <th data-col="total_emv_cr" class="num">Total EMV (Cr)</th>
            <th data-col="roi_multiple" class="num">ROI</th>
            <th data-col="blended_cpm_inr" class="num">CPM (&#8377;)</th>
            <th data-col="cpe_inr" class="num">CPE (&#8377;)</th>
            <th data-col="purchase_intent_lift_pct" class="num">Intent Lift</th>
            <th data-col="deal_verdict">Verdict</th>
          </tr>
        </thead>
        <tbody id="scoreBody"></tbody>
      </table>
    </div>
  </section>
</main>

<footer>
  <span>Statistical Findings: Playoff Match EMV Uplift <strong id="ftPlayoff"></strong> | Digital Bundling ROI Lift <strong id="ftBundle"></strong></span>
  <span>Calibrated Synthetic Nielsen-Style Benchmark Dataset | Python + SQLite + Excel + PowerPoint Portfolio</span>
</footer>

<div class="tooltip" id="tooltip"></div>

<script>
const SPONSORS = __SPONSORS_JSON__;
const STATS = __STATS_JSON__;

let sortCol = "roi_multiple";
let sortAsc = false;

const el = id => document.getElementById(id);
const tip = el("tooltip");

function populateFilters() {
  const uniq = key => [...new Set(SPONSORS.map(d => d[key]))].sort();
  uniq("franchise_id").forEach(v => el("fFranchise").add(new Option(v, v)));
  uniq("asset_name").forEach(v => el("fAsset").add(new Option(v, v)));
  uniq("category").forEach(v => el("fCategory").add(new Option(v, v)));
  SPONSORS.forEach(d => el("simSponsor").add(new Option(`${d.sponsor_id} — ${d.brand_name} (${d.franchise_id}, ${d.asset_name})`, d.sponsor_id)));
  el("simSponsor").value = "SP04";

  el("ftPlayoff").textContent = `+${STATS.playoff_vs_league_emv.uplift_pct}% (p = ${STATS.playoff_vs_league_emv.welch_p_value})`;
  el("ftBundle").textContent = `${STATS.digital_bundle_vs_unbundled.bundled_mean_roi}x vs ${STATS.digital_bundle_vs_unbundled.unbundled_mean_roi}x (p = ${STATS.digital_bundle_vs_unbundled.roi_p_value})`;
}

function getFiltered() {
  const fr = el("fFranchise").value;
  const as = el("fAsset").value;
  const ca = el("fCategory").value;
  const ve = el("fVerdict").value;
  const bu = el("fBundle").value;
  const q = el("tblSearch").value.trim().toLowerCase();

  return SPONSORS.filter(d => {
    if (fr !== "ALL" && d.franchise_id !== fr) return false;
    if (as !== "ALL" && d.asset_name !== as) return false;
    if (ca !== "ALL" && d.category !== ca) return false;
    if (ve !== "ALL" && d.deal_verdict !== ve) return false;
    if (bu !== "ALL" && String(d.is_bundled_digital) !== bu) return false;
    if (q && !(d.brand_name.toLowerCase().includes(q) || d.franchise_id.toLowerCase().includes(q) || d.category.toLowerCase().includes(q) || d.asset_name.toLowerCase().includes(q))) return false;
    return true;
  });
}

function showTip(evt, html) {
  tip.innerHTML = html;
  tip.style.display = "block";
  tip.style.left = Math.min(window.innerWidth - 270, evt.clientX + 14) + "px";
  tip.style.top = Math.min(window.innerHeight - 130, evt.clientY + 14) + "px";
}
function hideTip() { tip.style.display = "none"; }

function verdictColor(v) {
  if (v === "High-ROI Bargain") return "#10B981";
  if (v === "Fair Market Value") return "#D97706";
  return "#E11D48";
}
function verdictPill(v) {
  if (v === "High-ROI Bargain") return '<span class="pill pill-green">High-ROI Bargain</span>';
  if (v === "Fair Market Value") return '<span class="pill pill-amber">Fair Value</span>';
  return '<span class="pill pill-red">Overpriced</span>';
}

function updateKPIs(rows) {
  const n = rows.length;
  const spend = rows.reduce((s, d) => s + d.annual_fee_cr, 0);
  const emv = rows.reduce((s, d) => s + d.total_emv_cr, 0);
  const impr = rows.reduce((s, d) => s + d.total_quality_impressions_m, 0);
  const eng = rows.reduce((s, d) => s + d.social_engagements_k, 0);
  const bargains = rows.filter(d => d.deal_verdict === "High-ROI Bargain").length;

  el("kpiCount").textContent = n;
  el("kpiBargains").textContent = `${bargains} High-ROI deals (${n ? Math.round(bargains/n*100) : 0}%)`;
  el("kpiSpend").textContent = `₹${spend.toFixed(1)} Cr`;
  el("kpiEmv").textContent = `₹${emv.toFixed(1)} Cr`;
  el("kpiSurplus").textContent = `Net Surplus: ₹${(emv - spend).toFixed(1)} Cr`;
  el("kpiRoi").textContent = spend > 0 ? `${(emv / spend).toFixed(2)}x` : "--";
  el("kpiCpm").textContent = impr > 0 ? `₹${((spend * 10000) / impr).toFixed(0)}` : "--";
  el("kpiCpe").textContent = eng > 0 ? `₹${((spend * 10000) / eng).toFixed(1)}` : "--";
}

function drawScatter(rows) {
  const svg = el("chartScatter");
  svg.innerHTML = "";
  const W = 560, H = 310, pad = { l: 50, r: 20, t: 18, b: 38 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  const maxX = Math.max(70, ...rows.map(d => d.annual_fee_cr * 1.1));
  const maxY = Math.max(80, ...rows.map(d => d.total_emv_cr * 1.12));
  const sx = x => pad.l + (x / maxX) * iw;
  const sy = y => pad.t + ih - (y / maxY) * ih;

  const ns = "http://www.w3.org/2000/svg";
  const add = (tag, attrs, parent = svg) => {
    const node = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    parent.appendChild(node);
    return node;
  };

  // Grid & axes
  for (let i = 0; i <= 4; i++) {
    const yv = (maxY / 4) * i, yy = sy(yv);
    add("line", { x1: pad.l, x2: W - pad.r, y1: yy, y2: yy, stroke: "#E2E8F0", "stroke-dasharray": "3,3" });
    const t = add("text", { x: pad.l - 8, y: yy + 4, "text-anchor": "end", "font-size": 10, fill: "#64748B" });
    t.textContent = `₹${yv.toFixed(0)}`;
  }
  for (let i = 0; i <= 4; i++) {
    const xv = (maxX / 4) * i, xx = sx(xv);
    const t = add("text", { x: xx, y: H - 18, "text-anchor": "middle", "font-size": 10, fill: "#64748B" });
    t.textContent = `₹${xv.toFixed(0)}`;
  }
  add("text", { x: pad.l + iw / 2, y: H - 2, "text-anchor": "middle", "font-size": 10.5, "font-weight": "bold", fill: "#334155" }).textContent = "Annual Fee (INR Cr)";
  const ylab = add("text", { x: 14, y: pad.t + ih / 2, "text-anchor": "middle", "font-size": 10.5, "font-weight": "bold", fill: "#334155", transform: `rotate(-90 14 ${pad.t + ih / 2})` });
  ylab.textContent = "Total EMV (INR Cr)";

  // 1.0x and 2.0x lines
  const end1X = Math.min(maxX, maxY);
  add("line", { x1: sx(0), y1: sy(0), x2: sx(end1X), y2: sy(end1X), stroke: "#64748B", "stroke-dasharray": "4,4", "stroke-width": 1.2 });
  const end2X = Math.min(maxX, maxY / 2);
  add("line", { x1: sx(0), y1: sy(0), x2: sx(end2X), y2: sy(end2X * 2), stroke: "#10B981", "stroke-dasharray": "5,3", "stroke-width": 1.3 });

  rows.forEach(d => {
    const cx = sx(d.annual_fee_cr), cy = sy(d.total_emv_cr);
    const r = Math.max(5.5, Math.min(13, d.purchase_intent_lift_pct * 0.78));
    const c = add("circle", { cx, cy, r, fill: verdictColor(d.deal_verdict), "fill-opacity": 0.85, stroke: "#0B1F3A", "stroke-width": 1.1, style: "cursor:pointer" });
    c.addEventListener("mousemove", e => showTip(e, `<strong>${d.brand_name}</strong> (${d.franchise_id})<br/>${d.asset_name}<br/>Fee: ₹${d.annual_fee_cr.toFixed(1)} Cr | EMV: ₹${d.total_emv_cr.toFixed(1)} Cr<br/>ROI: <strong>${d.roi_multiple.toFixed(2)}x</strong> | CPM: ₹${d.blended_cpm_inr.toFixed(0)}<br/>Intent Lift: +${d.purchase_intent_lift_pct.toFixed(1)}%`));
    c.addEventListener("mouseleave", hideTip);
  });
}

function drawStack(rows) {
  const svg = el("chartStack");
  svg.innerHTML = "";
  const top = [...rows].sort((a, b) => b.total_emv_cr - a.total_emv_cr).slice(0, 10);
  const W = 560, H = 310, pad = { l: 140, r: 58, t: 10, b: 28 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  const maxV = Math.max(10, ...top.map(d => d.total_emv_cr * 1.1));
  const rowH = ih / Math.max(1, top.length);
  const ns = "http://www.w3.org/2000/svg";
  const add = (tag, attrs) => {
    const node = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    svg.appendChild(node);
    return node;
  };

  top.forEach((d, i) => {
    const y = pad.t + i * rowH + 4;
    const h = Math.max(10, rowH - 8);
    const wTv = (d.tv_emv_cr / maxV) * iw;
    const wOtt = (d.ott_emv_cr / maxV) * iw;
    const wSoc = (d.social_emv_cr / maxV) * iw;

    add("text", { x: pad.l - 6, y: y + h / 2 + 4, "text-anchor": "end", "font-size": 10.5, "font-weight": 600, fill: "#1E293B" }).textContent = `${d.brand_name} (${d.franchise_id})`;

    const g = add("g", { style: "cursor:pointer" });
    const r1 = document.createElementNS(ns, "rect");
    Object.entries({ x: pad.l, y, width: wTv, height: h, fill: "#0B1F3A" }).forEach(([k, v]) => r1.setAttribute(k, v));
    const r2 = document.createElementNS(ns, "rect");
    Object.entries({ x: pad.l + wTv, y, width: wOtt, height: h, fill: "#008B8B" }).forEach(([k, v]) => r2.setAttribute(k, v));
    const r3 = document.createElementNS(ns, "rect");
    Object.entries({ x: pad.l + wTv + wOtt, y, width: wSoc, height: h, fill: "#E09F3E" }).forEach(([k, v]) => r3.setAttribute(k, v));
    g.append(r1, r2, r3);
    g.addEventListener("mousemove", e => showTip(e, `<strong>${d.brand_name}</strong><br/>TV EMV: ₹${d.tv_emv_cr.toFixed(1)} Cr<br/>OTT EMV: ₹${d.ott_emv_cr.toFixed(1)} Cr<br/>Social EMV: ₹${d.social_emv_cr.toFixed(1)} Cr<br/><strong>Total: ₹${d.total_emv_cr.toFixed(1)} Cr (${d.roi_multiple.toFixed(2)}x)</strong>`));
    g.addEventListener("mouseleave", hideTip);

    add("text", { x: pad.l + wTv + wOtt + wSoc + 5, y: y + h / 2 + 4, "font-size": 10, "font-weight": 700, fill: "#0B1F3A" }).textContent = `₹${d.total_emv_cr.toFixed(1)}Cr`;
  });
}

function drawAssetBars(rows) {
  const svg = el("chartAsset");
  svg.innerHTML = "";
  const map = new Map();
  rows.forEach(d => {
    if (!map.has(d.asset_name)) map.set(d.asset_name, []);
    map.get(d.asset_name).push(d);
  });
  const agg = [...map.entries()].map(([name, arr]) => ({
    name,
    roi: arr.reduce((s, d) => s + d.roi_multiple, 0) / arr.length,
    cpm: arr.reduce((s, d) => s + d.blended_cpm_inr, 0) / arr.length,
    count: arr.length
  })).sort((a, b) => b.roi - a.roi);

  const W = 560, H = 270, pad = { l: 190, r: 75, t: 12, b: 28 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  const maxR = Math.max(2.5, ...agg.map(d => d.roi * 1.15));
  const rowH = ih / Math.max(1, agg.length);
  const ns = "http://www.w3.org/2000/svg";
  const add = (tag, attrs) => {
    const node = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    svg.appendChild(node);
    return node;
  };

  const x175 = pad.l + (1.75 / maxR) * iw;
  add("line", { x1: x175, x2: x175, y1: pad.t, y2: H - pad.b, stroke: "#0B1F3A", "stroke-dasharray": "4,3", "stroke-width": 1.2 });
  add("text", { x: x175, y: H - 8, "text-anchor": "middle", "font-size": 9.5, "font-weight": 700, fill: "#0B1F3A" }).textContent = "1.75x Fair Target";

  agg.forEach((d, i) => {
    const y = pad.t + i * rowH + 6;
    const h = Math.max(14, rowH - 12);
    const w = (d.roi / maxR) * iw;
    const col = d.roi >= 2.0 ? "#10B981" : (d.roi >= 1.35 ? "#008B8B" : "#E11D48");
    add("text", { x: pad.l - 8, y: y + h / 2 + 4, "text-anchor": "end", "font-size": 10.5, "font-weight": 600, fill: "#1E293B" }).textContent = d.name;
    add("rect", { x: pad.l, y, width: w, height: h, rx: 3, fill: col });
    add("text", { x: pad.l + w + 6, y: y + h / 2 + 4, "font-size": 10, "font-weight": 700, fill: "#0B1F3A", stroke: "#FFFFFF", "stroke-width": 3.5, "paint-order": "stroke" }).textContent = `${d.roi.toFixed(2)}x (₹${d.cpm.toFixed(0)})`;
  });
}

function updateSimulator() {
  const sp = SPONSORS.find(d => d.sponsor_id === el("simSponsor").value) || SPONSORS[0];
  const fAdj = Number(el("slFee").value) / 100;
  const pAdj = Number(el("slPlayoff").value) / 100;
  const bAdj = Number(el("slBundle").value) / 100;

  el("lblFee").textContent = `${fAdj >= 0 ? "+" : ""}${Math.round(fAdj * 100)}%`;
  el("lblPlayoff").textContent = `+${Math.round(pAdj * 100)}%`;
  el("lblBundle").textContent = `+${Math.round(bAdj * 100)}%`;

  const simFee = sp.annual_fee_cr * (1 + fAdj);
  const simTv = sp.tv_emv_cr * (1 + pAdj);
  const simOtt = sp.ott_emv_cr * (1 + pAdj) * (1 + bAdj);
  const simSoc = sp.social_emv_cr * (1 + pAdj) * (1 + bAdj);
  const simEmv = simTv + simOtt + simSoc;
  const simRoi = simEmv / simFee;
  const simFair = simEmv / 1.75;
  const verdict = simRoi >= 2.0 ? "High-ROI Bargain" : (simRoi >= 1.35 ? "Fair Market Value" : "Overpriced / Under-Leveraged");

  el("simFee").textContent = `₹${simFee.toFixed(2)} Cr`;
  el("simEmv").textContent = `₹${simEmv.toFixed(2)} Cr`;
  el("simRoi").textContent = `${simRoi.toFixed(2)}x (was ${sp.roi_multiple.toFixed(2)}x)`;
  el("simFair").textContent = `₹${simFair.toFixed(2)} Cr`;
  el("simVerdict").innerHTML = verdictPill(verdict);
}

function renderTable(rows) {
  const sorted = [...rows].sort((a, b) => {
    const va = a[sortCol], vb = b[sortCol];
    if (typeof va === "string") return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
    return sortAsc ? va - vb : vb - va;
  });
  const body = el("scoreBody");
  body.innerHTML = sorted.map(d => `
    <tr>
      <td><strong>${d.brand_name}</strong></td>
      <td>${d.franchise_id}</td>
      <td>${d.category}</td>
      <td>${d.asset_name}</td>
      <td class="num">₹${d.annual_fee_cr.toFixed(2)}</td>
      <td class="num">${d.avg_quality_index.toFixed(1)}</td>
      <td class="num"><strong>₹${d.total_emv_cr.toFixed(2)}</strong></td>
      <td class="num"><strong>${d.roi_multiple.toFixed(2)}x</strong></td>
      <td class="num">₹${d.blended_cpm_inr.toFixed(0)}</td>
      <td class="num">₹${d.cpe_inr.toFixed(1)}</td>
      <td class="num">+${d.purchase_intent_lift_pct.toFixed(1)}%</td>
      <td>${verdictPill(d.deal_verdict)}</td>
    </tr>
  `).join("");
}

function refresh() {
  const rows = getFiltered();
  updateKPIs(rows);
  drawScatter(rows);
  drawStack(rows);
  drawAssetBars(rows);
  renderTable(rows);
}

populateFilters();
["fFranchise", "fAsset", "fCategory", "fVerdict", "fBundle"].forEach(id => el(id).addEventListener("change", refresh));
el("tblSearch").addEventListener("input", refresh);
el("btnReset").addEventListener("click", () => {
  ["fFranchise", "fAsset", "fCategory", "fVerdict", "fBundle"].forEach(id => el(id).value = "ALL");
  el("tblSearch").value = "";
  refresh();
});
document.querySelectorAll("thead th[data-col]").forEach(th => {
  th.addEventListener("click", () => {
    const col = th.getAttribute("data-col");
    if (sortCol === col) sortAsc = !sortAsc;
    else { sortCol = col; sortAsc = typeof SPONSORS[0][col] === "string"; }
    refresh();
  });
});
["simSponsor", "slFee", "slPlayoff", "slBundle"].forEach(id => el(id).addEventListener("input", updateSimulator));

refresh();
updateSimulator();
</script>
</body>
</html>
"""


def main() -> None:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_PROCESSED_DIR / "sponsor_valuation_summary.csv")
    stats = json.loads((DATA_PROCESSED_DIR / "statistical_tests.json").read_text(encoding="utf-8"))

    cols = [
        "sponsor_id", "brand_name", "category", "franchise_id", "franchise_name",
        "market_tier", "made_playoffs", "asset_id", "asset_name", "annual_fee_cr",
        "is_bundled_digital", "avg_quality_index", "total_quality_impressions_m",
        "social_engagements_k", "tv_emv_cr", "ott_emv_cr", "social_emv_cr",
        "total_emv_cr", "net_value_surplus_cr", "roi_multiple", "blended_cpm_inr",
        "cpe_inr", "aided_recall_pct", "purchase_intent_lift_pct", "deal_verdict",
    ]
    records = df[cols].round(3).to_dict(orient="records")

    html = (
        HTML_TEMPLATE
        .replace("__SPONSORS_JSON__", json.dumps(records))
        .replace("__STATS_JSON__", json.dumps(stats))
    )
    out_path = DASHBOARD_DIR / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Saved interactive HTML dashboard to {out_path}")


if __name__ == "__main__":
    main()
