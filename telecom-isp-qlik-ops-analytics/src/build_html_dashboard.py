"""Generate a Qlik-Style Associative Interactive HTML Dashboard in dashboard/index.html.

Embeds an exact multi-dimensional OLAP cube from subscriber_ops_mart.csv so clicking
any filter pill (Circle, Segment, Provisioning Bucket, Node Health, Ticket Velocity)
applies Qlik's Green (Selected) / White (Associated) / Grey (Excluded) associative
logic and dynamically recalculates all KPIs, charts, and tables.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

from src.config import DASHBOARD_DIR, DATA_PROCESSED_DIR


def build_html_dashboard() -> Path:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        summary = json.load(f)

    mart = pd.read_csv(DATA_PROCESSED_DIR / "subscriber_ops_mart.csv")
    mart["prov_bucket"] = np.where(
        mart["provisioning_delay_hrs"] <= 48,
        "On-Time (<=48h)",
        np.where(mart["provisioning_delay_hrs"] <= 72, "Moderate (49-72h)", "Delayed (>72h)"),
    )
    mart["node_health"] = np.where(mart["is_hotspot_design"] == 1, "Hotspot Node", "Healthy Node")
    mart["velocity"] = np.where(mart["repeat_p1p2_30d_flag"] == 1, "Repeat P1/P2 (<=30d)", "Normal Velocity")
    mart["has_dispute"] = (mart["billing_dispute_tickets"] > 0).astype(int)

    cube = (
        mart.groupby(["circle", "segment", "prov_bucket", "node_health", "velocity"], as_index=False)
        .agg(
            subs=("subscriber_id", "count"),
            churned=("is_churned", "sum"),
            disputes=("has_dispute", "sum"),
            active_arr=("annualized_arr_usd", "sum"),
            churned_arr=("churned_arr_lost_usd", "sum"),
            net_collected=("net_collected_usd", "sum"),
            overcharge=("total_overcharge_usd", "sum"),
            dup_leak=("duplicate_credit_leak_usd", "sum"),
            tkt_cost=("ticket_cost_usd", "sum"),
        )
    )

    payload = {
        "cube": cube.to_dict(orient="records"),
        "nodes": summary["rc2_nodes_and_credits"]["top15_nodes"],
        "causes": summary["rc2_nodes_and_credits"]["incident_causes"],
        "plans": summary["plans"],
        "business_case": summary["business_case"],
    }
    embedded = json.dumps(payload)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Telecom / ISP Billing Leakage, Network SLA &amp; Churn Analytics (Qlik Associative View)</title>
  <style>
    :root {{
      --navy: #0f172a;
      --blue: #1d4ed8;
      --qlik: #009845;
      --qlik-soft: #dcfce7;
      --teal: #0d9488;
      --amber: #d97706;
      --coral: #e11d48;
      --slate: #475569;
      --muted: #64748b;
      --bg: #f1f5f9;
      --card: #ffffff;
      --border: #cbd5e1;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif; background: var(--bg); color: var(--navy); line-height: 1.45; }}
    header {{
      background: linear-gradient(135deg, var(--navy) 0%, #1e293b 65%, #064e3b 100%);
      color: #fff; padding: 20px 26px; border-bottom: 3px solid var(--qlik);
    }}
    .wrap {{ max-width: 1280px; margin: 0 auto; }}
    .hdr-flex {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px; }}
    .badge {{
      display: inline-block; background: rgba(0,152,69,0.22); color: #86efac;
      border: 1px solid rgba(134,239,172,0.4); padding: 3px 10px; border-radius: 999px;
      font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px;
    }}
    h1 {{ font-size: 21px; font-weight: 800; }}
    .sub {{ font-size: 12.5px; color: #cbd5e1; margin-top: 3px; }}
    .container {{ max-width: 1280px; margin: 18px auto 48px; padding: 0 20px; }}

    /* Qlik Associative Filter Bar */
    .qlik-bar {{
      background: #fff; border: 1px solid var(--border); border-radius: 12px;
      padding: 14px 16px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(15,23,42,0.04);
    }}
    .qlik-bar-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; flex-wrap: wrap; gap: 8px; }}
    .qlik-legend {{ font-size: 11.5px; color: var(--slate); display: flex; gap: 12px; align-items: center; }}
    .dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 4px; }}
    .clear-btn {{
      background: #f1f5f9; border: 1px solid var(--border); padding: 5px 12px; border-radius: 7px;
      font-size: 12px; font-weight: 700; cursor: pointer; color: var(--navy);
    }}
    .clear-btn:hover {{ background: #e2e8f0; }}
    .filter-groups {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
    .fg-title {{ font-size: 11px; font-weight: 800; color: var(--muted); text-transform: uppercase; margin-bottom: 6px; }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 5px; }}
    .q-pill {{
      padding: 4px 9px; border-radius: 6px; font-size: 11.5px; font-weight: 600; cursor: pointer;
      border: 1px solid var(--border); background: #fff; color: var(--navy); transition: all 0.12s;
    }}
    .q-pill.selected {{ background: var(--qlik); color: #fff; border-color: var(--qlik); }}
    .q-pill.excluded {{ background: #e2e8f0; color: #94a3b8; border-color: #cbd5e1; }}

    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 12px; margin-bottom: 16px; }}
    .kpi {{
      background: #fff; border: 1px solid var(--border); border-radius: 12px;
      padding: 13px 15px; border-left: 4px solid var(--blue);
    }}
    .kpi.green {{ border-left-color: var(--qlik); }}
    .kpi.coral {{ border-left-color: var(--coral); }}
    .kpi.amber {{ border-left-color: var(--amber); }}
    .kpi-lbl {{ font-size: 10.5px; font-weight: 700; color: var(--muted); text-transform: uppercase; }}
    .kpi-val {{ font-size: 22px; font-weight: 800; margin: 3px 0 2px; }}
    .kpi-note {{ font-size: 11.5px; color: var(--slate); }}

    .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }}
    .tab-btn {{
      background: #fff; border: 1px solid var(--border); color: var(--slate);
      padding: 9px 16px; border-radius: 9px; font-size: 13px; font-weight: 700; cursor: pointer;
    }}
    .tab-btn.active {{ background: var(--navy); color: #fff; border-color: var(--navy); }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}

    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(390px, 1fr)); gap: 16px; margin-bottom: 16px; }}
    .card {{ background: #fff; border: 1px solid var(--border); border-radius: 12px; padding: 18px; margin-bottom: 16px; }}
    .card h2 {{ font-size: 15px; font-weight: 800; margin-bottom: 4px; }}
    .card-desc {{ font-size: 12px; color: var(--muted); margin-bottom: 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th, td {{ padding: 8px 9px; border-bottom: 1px solid #e2e8f0; text-align: left; }}
    th {{ background: #f8fafc; font-size: 11px; text-transform: uppercase; color: var(--slate); font-weight: 700; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .bar-row {{ margin-bottom: 10px; }}
    .bar-meta {{ display: flex; justify-content: space-between; font-size: 12px; font-weight: 600; margin-bottom: 3px; }}
    .track {{ width: 100%; height: 18px; background: #f1f5f9; border-radius: 5px; overflow: hidden; }}
    .fill {{ height: 100%; border-radius: 5px; }}
    .tag {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 10.5px; font-weight: 700; }}
    .tag.hot {{ background: #ffe4e6; color: #9f1239; }}
    .tag.ok {{ background: #dcfce7; color: #166534; }}
    .slider-row {{ margin-bottom: 13px; }}
    .slider-row label {{ display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 600; margin-bottom: 4px; }}
    input[type="range"] {{ width: 100%; accent-color: var(--qlik); }}
    footer {{ text-align: center; font-size: 12px; color: var(--muted); padding: 14px; }}
  </style>
</head>
<body>
  <header>
    <div class="wrap hdr-flex">
      <div>
        <div class="badge">Qlik Associative Model + SQL RCA</div>
        <h1>Telecom / ISP Billing Leakage, Network SLA &amp; Churn Root-Cause Explorer</h1>
        <div class="sub">12,000 Clean Subscribers &bull; 48 OLT Nodes &bull; 2,443 Incidents &bull; 5,774 Tickets &bull; 51,234 Invoices</div>
      </div>
      <div style="text-align:right; font-size:12px; color:#cbd5e1;">
        <div><strong>3-Year Business Case ROI:</strong> <span style="color:#86efac; font-weight:800;">258.4% (10.0-Mo Payback)</span></div>
        <div>Net Annual Benefit: <strong>$442,021 / yr</strong></div>
      </div>
    </div>
  </header>

  <div class="container">
    <!-- Qlik Associative Filter Bar -->
    <div class="qlik-bar">
      <div class="qlik-bar-top">
        <div style="font-size:13px; font-weight:800;">Qlik Associative Selection Pane</div>
        <div class="qlik-legend">
          <span><i class="dot" style="background:var(--qlik);"></i>Selected</span>
          <span><i class="dot" style="background:#fff; border:1px solid var(--border);"></i>Associated</span>
          <span><i class="dot" style="background:#e2e8f0;"></i>Excluded</span>
          <button class="clear-btn" id="clear-filters">Clear Selections</button>
        </div>
      </div>
      <div class="filter-groups" id="filter-groups"></div>
    </div>

    <div class="kpi-grid" id="kpi-grid"></div>

    <div class="tabs">
      <button class="tab-btn active" data-tab="exec">1. Executive Financial &amp; Churn</button>
      <button class="tab-btn" data-tab="nodes">2. Network Node SLA &amp; Pareto</button>
      <button class="tab-btn" data-tab="bizcase">3. Systems RCA &amp; Business Case Simulator</button>
    </div>

    <div class="panel active" id="tab-exec">
      <div class="grid-2">
        <div class="card">
          <h2>RC1: Provisioning Delay Impact (Disputes &amp; Churn)</h2>
          <div class="card-desc">Billing starts at Order Date instead of ONT_Provisioned, driving 5.47x billing disputes on &gt;72h installs.</div>
          <div id="rc1-bars"></div>
        </div>
        <div class="card">
          <h2>Telecom Circle Financial &amp; Operational Scorecard</h2>
          <div class="card-desc">Updates dynamically with associative selections above.</div>
          <table id="circle-table"></table>
        </div>
      </div>
      <div class="card">
        <h2>Plan Tier Revenue Assurance &amp; Churned ARR Exposure</h2>
        <div class="card-desc">SME Dedicated ($179 ARPU) and Enterprise DIA ($499 ARPU) represent 44% of total churned ARR losses.</div>
        <table id="plan-table"></table>
      </div>
    </div>

    <div class="panel" id="tab-nodes">
      <div class="grid-2">
        <div class="card">
          <h2>RC2: Top 15 Fiber OLT Nodes Ranked by Downtime (RANK)</h2>
          <div class="card-desc">Top 8 Legacy-GPON-v1 hotspot nodes drive 72.9% of downtime and 100% of SLA + duplicate credit leakage.</div>
          <div style="max-height:380px; overflow:auto;">
            <table id="node-table"></table>
          </div>
        </div>
        <div class="card">
          <h2>Network Downtime by Technical Root Cause</h2>
          <div class="card-desc">Backhaul Congestion &amp; OLT Power Faults account for 66% of total outage hours.</div>
          <div id="cause-bars"></div>
        </div>
      </div>
    </div>

    <div class="panel" id="tab-bizcase">
      <div class="card">
        <h2>Proposed Systems Solutions &amp; 3-Year ROI Summary</h2>
        <div class="card-desc">Three targeted engineering &amp; Qlik initiatives addressing all three root causes.</div>
        <table id="bc-table"></table>
      </div>
      <div class="grid-2">
        <div class="card">
          <h2>Interactive Business Case Sensitivity Simulator</h2>
          <div class="card-desc">Stress-test benefit capture realization % and CapEx overrun risk.</div>
          <div class="slider-row">
            <label><span>Benefit Capture Realization (%)</span><span id="lbl-real">100%</span></label>
            <input type="range" id="sl-real" min="50" max="125" step="5" value="100" />
          </div>
          <div class="slider-row">
            <label><span>CapEx Overrun / Efficiency Multiplier</span><span id="lbl-capx">1.00x</span></label>
            <input type="range" id="sl-capx" min="0.80" max="1.50" step="0.05" value="1.00" />
          </div>
        </div>
        <div class="card" style="background:linear-gradient(135deg,#ecfdf5 0%,#eff6ff 100%); border-color:#86efac;">
          <h2>Simulated 3-Year Business Case Output</h2>
          <div class="card-desc">Live recalculated financial return for executive sign-off.</div>
          <div class="kpi-grid" id="sim-out" style="margin-bottom:0;"></div>
        </div>
      </div>
    </div>
  </div>

  <footer>Telecom / ISP Billing Leakage, Network SLA &amp; Churn Root-Cause Analytics &bull; SQLite + Qlik Associative Engine Simulation</footer>

  <script>
    const DATA = {embedded};
    const fmtN = (n) => Math.round(n).toLocaleString("en-US");
    const fmtUSD = (n) => "$" + Math.round(n).toLocaleString("en-US");

    const DIMS = [
      {{ key: "circle", label: "Telecom Circle" }},
      {{ key: "segment", label: "Customer Segment" }},
      {{ key: "prov_bucket", label: "Provisioning Bucket" }},
      {{ key: "node_health", label: "Node Health Tier" }},
      {{ key: "velocity", label: "Repeat Ticket Risk" }},
    ];

    const state = {{}};
    DIMS.forEach(d => state[d.key] = null);

    const uniqueVals = {{}};
    DIMS.forEach(d => {{
      uniqueVals[d.key] = [...new Set(DATA.cube.map(r => r[d.key]))].sort();
    }});

    function getFiltered(excludeKey = null) {{
      return DATA.cube.filter(r =>
        DIMS.every(d => (d.key === excludeKey) || !state[d.key] || r[d.key] === state[d.key])
      );
    }}

    function renderFilters() {{
      const wrap = document.getElementById("filter-groups");
      wrap.innerHTML = DIMS.map(d => {{
        const avail = new Set(getFiltered(d.key).map(r => r[d.key]));
        const pills = uniqueVals[d.key].map(v => {{
          const cls = state[d.key] === v ? "selected" : (avail.has(v) ? "" : "excluded");
          return `<button class="q-pill ${{cls}}" data-dim="${{d.key}}" data-val="${{v}}">${{v}}</button>`;
        }}).join("");
        return `<div><div class="fg-title">${{d.label}}</div><div class="pills">${{pills}}</div></div>`;
      }}).join("");

      wrap.querySelectorAll(".q-pill").forEach(btn => {{
        btn.addEventListener("click", () => {{
          const dim = btn.dataset.dim, val = btn.dataset.val;
          state[dim] = (state[dim] === val) ? null : val;
          renderAll();
        }});
      }});
    }}

    document.getElementById("clear-filters").addEventListener("click", () => {{
      DIMS.forEach(d => state[d.key] = null);
      renderAll();
    }});

    document.querySelectorAll(".tab-btn").forEach(b => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach(x => x.classList.remove("active"));
        document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
        b.classList.add("active");
        document.getElementById("tab-" + b.dataset.tab).classList.add("active");
      }});
    }});

    function renderAll() {{
      renderFilters();
      const rows = getFiltered();
      const tot = rows.reduce((a, r) => ({{
        subs: a.subs + r.subs,
        churned: a.churned + r.churned,
        disputes: a.disputes + r.disputes,
        active_arr: a.active_arr + r.active_arr,
        churned_arr: a.churned_arr + r.churned_arr,
        net_collected: a.net_collected + r.net_collected,
        overcharge: a.overcharge + r.overcharge,
        dup_leak: a.dup_leak + r.dup_leak,
      }}), {{ subs:0, churned:0, disputes:0, active_arr:0, churned_arr:0, net_collected:0, overcharge:0, dup_leak:0 }});

      const churnPct = tot.subs ? (100 * tot.churned / tot.subs).toFixed(2) : "0.00";
      const dispPct = tot.subs ? (100 * tot.disputes / tot.subs).toFixed(2) : "0.00";
      const leakTot = tot.overcharge + tot.dup_leak;

      document.getElementById("kpi-grid").innerHTML = [
        {{ lbl: "Selected Subscribers", val: fmtN(tot.subs), note: `${{fmtN(tot.churned)}} churned (${{churnPct}}%)`, cls: "" }},
        {{ lbl: "Active ARR", val: fmtUSD(tot.active_arr), note: `6-Mo Collected: ${{fmtUSD(tot.net_collected)}}`, cls: "green" }},
        {{ lbl: "Churned ARR Lost", val: fmtUSD(tot.churned_arr), note: `Billing Dispute Rate: ${{dispPct}}%`, cls: "coral" }},
        {{ lbl: "Billing + Credit Leakage", val: fmtUSD(leakTot), note: `Overcharge ${{fmtUSD(tot.overcharge)}} | Dup ${{fmtUSD(tot.dup_leak)}}`, cls: "amber" }},
        {{ lbl: "3-Yr Program Net Value", val: "+" + fmtUSD(DATA.business_case.three_yr_net_value_usd), note: `${{DATA.business_case.three_yr_roi_pct}}% ROI (${{DATA.business_case.blended_payback_months}}m payback)`, cls: "green" }},
      ].map(k => `
        <div class="kpi ${{k.cls}}">
          <div class="kpi-lbl">${{k.lbl}}</div>
          <div class="kpi-val">${{k.val}}</div>
          <div class="kpi-note">${{k.note}}</div>
        </div>`).join("");

      // RC1 Bars
      const buckets = ["On-Time (<=48h)", "Moderate (49-72h)", "Delayed (>72h)"];
      document.getElementById("rc1-bars").innerHTML = buckets.map(b => {{
        const subR = rows.filter(r => r.prov_bucket === b);
        const s = subR.reduce((x, r) => x + r.subs, 0);
        const d = subR.reduce((x, r) => x + r.disputes, 0);
        const c = subR.reduce((x, r) => x + r.churned, 0);
        const dPct = s ? (100 * d / s) : 0;
        const cPct = s ? (100 * c / s) : 0;
        return `
          <div class="bar-row">
            <div class="bar-meta"><span>${{b}} (n=${{fmtN(s)}})</span><span>Dispute: <strong>${{dPct.toFixed(1)}}%</strong> &bull; Churn: <strong>${{cPct.toFixed(1)}}%</strong></span></div>
            <div class="track"><div class="fill" style="width:${{Math.min(100, dPct).toFixed(1)}}%; background:${{b.includes('Delayed') ? 'var(--coral)' : 'var(--teal)'}};"></div></div>
          </div>`;
      }}).join("");

      // Circle Scorecard
      const cMap = {{}};
      rows.forEach(r => {{
        if (!cMap[r.circle]) cMap[r.circle] = {{ circle: r.circle, subs:0, churned:0, collected:0, leak:0 }};
        cMap[r.circle].subs += r.subs;
        cMap[r.circle].churned += r.churned;
        cMap[r.circle].collected += r.net_collected;
        cMap[r.circle].leak += r.dup_leak;
      }});
      const cArr = Object.values(cMap).sort((a,b) => (b.churned/(b.subs||1)) - (a.churned/(a.subs||1)));
      document.getElementById("circle-table").innerHTML = `
        <thead><tr><th>Circle</th><th class="num">Subs</th><th class="num">Churn %</th><th class="num">Collected</th><th class="num">Dup Leak</th></tr></thead>
        <tbody>${{cArr.map(c => `
          <tr>
            <td><strong>${{c.circle}}</strong></td>
            <td class="num">${{fmtN(c.subs)}}</td>
            <td class="num"><strong>${{(100*c.churned/(c.subs||1)).toFixed(2)}}%</strong></td>
            <td class="num">${{fmtUSD(c.collected)}}</td>
            <td class="num">${{fmtUSD(c.leak)}}</td>
          </tr>`).join("")}}</tbody>`;

      // Plan Table (dynamic from selection!)
      const pMap = {{}};
      rows.forEach(r => {{
        if (!pMap[r.segment]) pMap[r.segment] = {{ seg: r.segment, subs:0, churned:0, active:0, lost:0 }};
        pMap[r.segment].subs += r.subs;
        pMap[r.segment].churned += r.churned;
        pMap[r.segment].active += r.active_arr;
        pMap[r.segment].lost += r.churned_arr;
      }});
      document.getElementById("plan-table").innerHTML = `
        <thead><tr><th>Customer Segment</th><th class="num">Subscribers</th><th class="num">Churned</th><th class="num">Churn %</th><th class="num">Active ARR</th><th class="num">Churned ARR Lost</th></tr></thead>
        <tbody>${{Object.values(pMap).sort((a,b)=>b.lost-a.lost).map(p => `
          <tr>
            <td><strong>${{p.seg}}</strong></td>
            <td class="num">${{fmtN(p.subs)}}</td>
            <td class="num">${{fmtN(p.churned)}}</td>
            <td class="num">${{(100*p.churned/(p.subs||1)).toFixed(2)}}%</td>
            <td class="num">${{fmtUSD(p.active)}}</td>
            <td class="num"><strong>${{fmtUSD(p.lost)}}</strong></td>
          </tr>`).join("")}}</tbody>`;
    }}

    // Static Node & Root Cause & Business Case Tables
    document.getElementById("node-table").innerHTML = `
      <thead><tr><th>Rank</th><th>Node</th><th>Circle</th><th class="num">Downtime</th><th class="num">SLA Breaches</th><th class="num">Churn %</th><th class="num">Credits</th><th>Tier</th></tr></thead>
      <tbody>${{DATA.nodes.map(n => `
        <tr>
          <td>#${{n.downtime_rank}}</td>
          <td><strong>${{n.node_name}}</strong></td>
          <td>${{n.circle}}</td>
          <td class="num">${{n.downtime_hrs}}h</td>
          <td class="num">${{n.sla_breaches}}</td>
          <td class="num">${{n.churn_pct}}%</td>
          <td class="num">${{fmtUSD(n.total_credits_usd)}}</td>
          <td><span class="tag ${{n.is_hotspot_design ? 'hot' : 'ok'}}">${{n.is_hotspot_design ? 'Hotspot' : 'Healthy'}}</span></td>
        </tr>`).join("")}}</tbody>`;

    const maxD = Math.max(...DATA.causes.map(c => c.downtime_hrs));
    document.getElementById("cause-bars").innerHTML = DATA.causes.map(c => `
      <div class="bar-row">
        <div class="bar-meta"><span>${{c.root_cause}}</span><span>${{c.downtime_hrs}} hrs (${{c.sla_breaches}} SLA breaches)</span></div>
        <div class="track"><div class="fill" style="width:${{(100*c.downtime_hrs/maxD).toFixed(1)}}%; background:var(--blue);"></div></div>
      </div>`).join("");

    document.getElementById("bc-table").innerHTML = `
      <thead><tr><th>Proposed Systems Solution</th><th class="num">1-Time CapEx</th><th class="num">Annual OpEx</th><th class="num">Net Annual Benefit</th><th class="num">Payback</th><th class="num">3-Yr Net Value</th><th class="num">3-Yr ROI</th></tr></thead>
      <tbody>${{DATA.business_case.solutions.map(s => `
        <tr>
          <td><strong>${{s.name}}</strong></td>
          <td class="num">${{fmtUSD(s.capex_usd)}}</td>
          <td class="num">${{fmtUSD(s.opex_annual_usd)}}</td>
          <td class="num"><strong>${{fmtUSD(s.net_annual_benefit_usd)}}</strong></td>
          <td class="num">${{s.payback_months}} mo</td>
          <td class="num" style="color:var(--qlik); font-weight:800;">+${{fmtUSD(s.three_yr_net_value_usd)}}</td>
          <td class="num"><strong>${{s.three_yr_roi_pct}}%</strong></td>
        </tr>`).join("")}}</tbody>`;

    function updateSim() {{
      const real = parseFloat(document.getElementById("sl-real").value) / 100.0;
      const capxM = parseFloat(document.getElementById("sl-capx").value);
      document.getElementById("lbl-real").textContent = Math.round(real * 100) + "%";
      document.getElementById("lbl-capx").textContent = capxM.toFixed(2) + "x";

      const capex = DATA.business_case.total_capex_usd * capxM;
      const opex = DATA.business_case.total_annual_opex_usd;
      const gross = DATA.business_case.total_gross_annual_benefit_usd * real;
      const netAnn = gross - opex;
      const threeYr = (3 * netAnn) - capex;
      const payback = netAnn > 0 ? (capex / (netAnn / 12)).toFixed(1) : "N/A";
      const roi = (100 * threeYr / capex).toFixed(1);

      document.getElementById("sim-out").innerHTML = `
        <div class="kpi"><div class="kpi-lbl">Adjusted CapEx</div><div class="kpi-val">${{fmtUSD(capex)}}</div></div>
        <div class="kpi green"><div class="kpi-lbl">Net Annual Benefit</div><div class="kpi-val">${{fmtUSD(netAnn)}}</div></div>
        <div class="kpi green"><div class="kpi-lbl">3-Yr Net Value</div><div class="kpi-val" style="color:var(--qlik);">+${{fmtUSD(threeYr)}}</div></div>
        <div class="kpi"><div class="kpi-lbl">Payback / 3-Yr ROI</div><div class="kpi-val">${{payback}}m / ${{roi}}%</div></div>`;
    }}
    document.getElementById("sl-real").addEventListener("input", updateSim);
    document.getElementById("sl-capx").addEventListener("input", updateSim);
    updateSim();
    renderAll();
  </script>
</body>
</html>
"""
    out = DASHBOARD_DIR / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Saved Qlik Associative HTML Dashboard -> {out}")
    return out


if __name__ == "__main__":
    build_html_dashboard()
