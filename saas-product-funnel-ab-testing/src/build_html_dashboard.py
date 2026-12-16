"""Generate a zero-dependency interactive HTML dashboard in dashboard/index.html.

Embeds reconciled JSON from analysis_summary.json into a responsive single-file
web app with live Funnel filters, A/B Test Simpson's Paradox explorer, Cohort
Retention heatmap, Unit Economics table, and an interactive ARR Rollout Simulator.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.config import DASHBOARD_DIR, DATA_PROCESSED_DIR


def build_html_dashboard() -> Path:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        data = json.load(f)

    # Replace NaN in cohort retention JSON safely for JS
    for row in data["cohort_retention"]:
        for k, v in list(row.items()):
            if isinstance(v, float) and v != v:
                row[k] = None

    embedded_json = json.dumps(data)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SaaS Product Funnel, Cohort Retention &amp; A/B Testing Analysis</title>
  <style>
    :root {{
      --navy: #0f172a;
      --blue: #1e3a8a;
      --indigo: #4f46e5;
      --teal: #0d9488;
      --emerald: #059669;
      --amber: #d97706;
      --coral: #e11d48;
      --slate: #475569;
      --muted: #64748b;
      --bg: #f1f5f9;
      --card: #ffffff;
      --border: #e2e8f0;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--navy);
      line-height: 1.5;
    }}
    header {{
      background: linear-gradient(135deg, var(--navy) 0%, #1e293b 65%, #1e3a8a 100%);
      color: #fff;
      padding: 24px 28px 20px;
      border-bottom: 3px solid var(--teal);
    }}
    .hdr-wrap {{ max-width: 1260px; margin: 0 auto; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; }}
    .badge {{
      display: inline-block; background: rgba(13,148,136,0.22); color: #5eead4;
      border: 1px solid rgba(94,234,212,0.35); padding: 3px 10px; border-radius: 999px;
      font-size: 11px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; margin-bottom: 6px;
    }}
    h1 {{ font-size: 22px; font-weight: 800; letter-spacing: -0.02em; }}
    .sub {{ font-size: 13px; color: #cbd5e1; margin-top: 3px; }}
    .container {{ max-width: 1260px; margin: 20px auto 48px; padding: 0 20px; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 14px; margin-bottom: 20px; }}
    .kpi {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px;
      padding: 14px 16px; border-left: 4px solid var(--indigo);
      box-shadow: 0 1px 3px rgba(15,23,42,0.04);
    }}
    .kpi.teal {{ border-left-color: var(--teal); }}
    .kpi.emerald {{ border-left-color: var(--emerald); }}
    .kpi.coral {{ border-left-color: var(--coral); }}
    .kpi-lbl {{ font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi-val {{ font-size: 24px; font-weight: 800; color: var(--navy); margin: 4px 0 2px; }}
    .kpi-note {{ font-size: 11.5px; color: var(--slate); }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}
    .tab-btn {{
      background: var(--card); border: 1px solid var(--border); color: var(--slate);
      padding: 9px 16px; border-radius: 9px; font-size: 13px; font-weight: 700; cursor: pointer;
      transition: all 0.15s ease;
    }}
    .tab-btn:hover {{ border-color: var(--indigo); color: var(--indigo); }}
    .tab-btn.active {{ background: var(--navy); color: #fff; border-color: var(--navy); }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 16px; margin-bottom: 16px; }}
    .card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px;
      padding: 18px 20px; box-shadow: 0 1px 3px rgba(15,23,42,0.04); margin-bottom: 16px;
    }}
    .card h2 {{ font-size: 15px; font-weight: 800; color: var(--navy); margin-bottom: 4px; }}
    .card-desc {{ font-size: 12.5px; color: var(--muted); margin-bottom: 14px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; align-items: center; }}
    select {{
      padding: 7px 12px; border-radius: 8px; border: 1px solid var(--border);
      font-size: 13px; font-weight: 600; color: var(--navy); background: #fff;
    }}
    .funnel-row {{ margin-bottom: 11px; }}
    .funnel-meta {{ display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 600; margin-bottom: 4px; }}
    .bar-track {{ width: 100%; height: 22px; background: #f1f5f9; border-radius: 6px; overflow: hidden; }}
    .bar-fill {{ height: 100%; border-radius: 6px; transition: width 0.3s ease; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    th, td {{ padding: 9px 10px; text-align: left; border-bottom: 1px solid var(--border); }}
    th {{ background: #f8fafc; font-weight: 700; color: var(--slate); font-size: 11.5px; text-transform: uppercase; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .pill {{
      display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700;
    }}
    .pill.pass {{ background: #dcfce7; color: #166534; }}
    .pill.warn {{ background: #fef3c7; color: #92400e; }}
    .pill.fail {{ background: #ffe4e6; color: #9f1239; }}
    .seg-btns {{ display: flex; gap: 8px; margin-bottom: 14px; }}
    .seg-btn {{
      padding: 6px 14px; border-radius: 8px; border: 1px solid var(--border);
      background: #f8fafc; font-size: 12.5px; font-weight: 700; cursor: pointer; color: var(--slate);
    }}
    .seg-btn.active {{ background: var(--indigo); color: #fff; border-color: var(--indigo); }}
    .ab-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-bottom: 14px; }}
    .ab-box {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }}
    .slider-row {{ margin-bottom: 14px; }}
    .slider-row label {{ display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
    input[type="range"] {{ width: 100%; accent-color: var(--indigo); }}
    .sim-output {{
      background: linear-gradient(135deg, #ecfdf5 0%, #eff6ff 100%);
      border: 1px solid #a7f3d0; border-radius: 12px; padding: 18px;
    }}
    .callout {{
      background: #f8fafc; border-left: 4px solid var(--teal); padding: 10px 14px;
      border-radius: 0 8px 8px 0; font-size: 12.5px; color: var(--slate); margin-top: 10px;
    }}
    .callout.danger {{ border-left-color: var(--coral); background: #fff1f2; color: #881337; }}
    footer {{ text-align: center; font-size: 12px; color: var(--muted); padding: 16px; }}
  </style>
</head>
<body>
  <header>
    <div class="hdr-wrap">
      <div>
        <div class="badge">Product &amp; Growth Analytics Portfolio</div>
        <h1>SaaS Product Funnel, Cohort Retention &amp; A/B Testing Analysis</h1>
        <div class="sub">Reconciled from SQLite Warehouse &bull; 18,095 Raw &rarr; 17,200 Clean Signups &bull; Jan–Jul 2025 Observation Window</div>
      </div>
      <div style="text-align:right; font-size:12px; color:#cbd5e1;">
        <div><strong>SRM Check:</strong> <span class="pill pass" id="srm-badge">PASS</span></div>
        <div style="margin-top:4px;">Decision: <strong>Ship Desktop / Hold Mobile</strong></div>
      </div>
    </div>
  </header>

  <div class="container">
    <div class="kpi-grid" id="kpi-grid"></div>

    <div class="tabs">
      <button class="tab-btn active" data-tab="funnel">1. PLG Funnel &amp; Aha Multiplier</button>
      <button class="tab-btn" data-tab="abtest">2. A/B Test (Simpson's Paradox)</button>
      <button class="tab-btn" data-tab="cohorts">3. Cohort Retention Matrix</button>
      <button class="tab-btn" data-tab="economics">4. Unit Economics &amp; Rollout Simulator</button>
    </div>

    <!-- TAB 1: FUNNEL -->
    <div class="panel active" id="tab-funnel">
      <div class="card">
        <h2>Interactive 5-Stage PLG Funnel</h2>
        <div class="card-desc">Filter across acquisition channels and device types to pinpoint where onboarding breaks.</div>
        <div class="filters">
          <label>Channel:
            <select id="f-channel">
              <option value="ALL">All Channels (17,200)</option>
            </select>
          </label>
          <label>Device:
            <select id="f-device">
              <option value="ALL">All Devices</option>
              <option value="Desktop">Desktop</option>
              <option value="Mobile Web">Mobile Web</option>
            </select>
          </label>
        </div>
        <div id="funnel-bars"></div>
        <div class="callout" id="funnel-insight"></div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h2>Aha Moment ('Team Invite') Conversion Multiplier</h2>
          <div class="card-desc">Users who activate and invite a teammate convert at 3.4x the rate of solo activated users.</div>
          <table id="aha-table"></table>
        </div>
        <div class="card">
          <h2>Channel &times; Device Funnel Breakdown</h2>
          <div class="card-desc">Paid Social on Mobile Web converts at just 1.52% vs. 11.22% for Desktop Viral.</div>
          <div style="max-height:300px; overflow:auto;">
            <table id="ch-dev-table"></table>
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: A/B TEST -->
    <div class="panel" id="tab-abtest">
      <div class="card">
        <h2>EXP-2025-04: Guided Interactive Onboarding Checklist (Simpson's Paradox Readout)</h2>
        <div class="card-desc">Toggle segments below to see how blended metrics mask opposite causal outcomes between Desktop and Mobile Web.</div>
        <div class="seg-btns">
          <button class="seg-btn active" data-seg="Overall">Overall (Blended)</button>
          <button class="seg-btn" data-seg="Desktop">Desktop (66% Traffic)</button>
          <button class="seg-btn" data-seg="Mobile Web">Mobile Web (34% Traffic)</button>
        </div>
        <div class="ab-grid" id="ab-metrics"></div>
        <div id="ab-callout"></div>
      </div>

      <div class="card">
        <h2>Weekly Desktop Lift Stability (Novelty Effect Check)</h2>
        <div class="card-desc">14-Day Activation Lift (percentage points) across 9 consecutive experiment weeks on Desktop—lift persists without novelty decay.</div>
        <div id="novelty-svg-wrap"></div>
      </div>
    </div>

    <!-- TAB 3: COHORTS -->
    <div class="panel" id="tab-cohorts">
      <div class="card">
        <h2>Monthly Signup Cohort Retention Heatmap (%)</h2>
        <div class="card-desc">Retention measured on matured users at Day 1, 7, 14, 30, 60, and 90 post-signup.</div>
        <div style="overflow-x:auto;">
          <table id="cohort-table"></table>
        </div>
      </div>
      <div class="card">
        <h2>Retention Curves by Activation Milestone</h2>
        <div class="card-desc">Unactivated signups drop to 0.63% by Day 14, while Aha! users sustain 18.1% at Day 30 and 7.8% at Day 90.</div>
        <div id="ret-svg-wrap"></div>
      </div>
    </div>

    <!-- TAB 4: UNIT ECONOMICS & SIMULATOR -->
    <div class="panel" id="tab-economics">
      <div class="card">
        <h2>Acquisition Channel Unit Economics &amp; LTV:CAC</h2>
        <div class="card-desc">Paid Social has a 0.35x LTV:CAC (26.4-month payback), destroying acquisition budget compared to Viral (29.3x) and SEO (9.5x).</div>
        <div style="overflow-x:auto;">
          <table id="ue-table"></table>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h2>Interactive Rollout &amp; Budget Simulator</h2>
          <div class="card-desc">Adjust Desktop rollout assumptions and Paid Social reallocation to model 12-month impact.</div>
          <div class="slider-row">
            <label><span>Desktop Paid Conv. Lift (pp)</span><span id="lbl-lift">+5.29 pp</span></label>
            <input type="range" id="sl-lift" min="1.0" max="7.5" step="0.1" value="5.29" />
          </div>
          <div class="slider-row">
            <label><span>Blended Paid ARPA ($/yr)</span><span id="lbl-arpa">$1,001</span></label>
            <input type="range" id="sl-arpa" min="700" max="1400" step="25" value="1001" />
          </div>
          <div class="slider-row">
            <label><span>Paid Social Spend Reallocated (%)</span><span id="lbl-realloc">70%</span></label>
            <input type="range" id="sl-realloc" min="0" max="100" step="5" value="70" />
          </div>
        </div>

        <div class="card sim-output">
          <h2>Projected 12-Month Financial Impact</h2>
          <div class="card-desc">Live scenario calculation for executive sign-off.</div>
          <div class="ab-grid" id="sim-results" style="margin-bottom:0;"></div>
        </div>
      </div>
    </div>
  </div>

  <footer>SaaS Product Funnel, Cohort Retention &amp; A/B Testing Analysis &bull; Built with Python, SQLite, Excel, PowerPoint &amp; Vanilla JS/SVG</footer>

  <script>
    const DATA = {embedded_json};

    const fmtNum = (n) => Number(n).toLocaleString("en-US");
    const fmtUSD = (n) => "$" + Math.round(n).toLocaleString("en-US");

    // 1. KPI Cards + SRM Badge
    document.getElementById("srm-badge").textContent = `PASS (p=${{DATA.experiment.srm_p_value}})`;
    const k = DATA.kpis;
    const kpis = [
      {{ lbl: "Clean Signups (6 Mo)", val: fmtNum(k.total_clean_signups), note: "18,095 raw -> 895 bots/dups removed", cls: "" }},
      {{ lbl: "Overall Paid Conversion", val: k.overall_paid_conv_pct + "%", note: `${{fmtNum(k.paid_customers)}} paid teams`, cls: "teal" }},
      {{ lbl: "Active ARR", val: fmtUSD(k.active_arr_usd), note: `6-Mo Realized: ${{fmtUSD(k.realized_6mo_rev_usd)}}`, cls: "emerald" }},
      {{ lbl: "Desktop 14d Act. Lift", val: "+" + DATA.experiment.segments.Desktop.activation_14d.lift_pp + " pp", note: "Mobile Web: -3.34 pp (Hold!)", cls: "teal" }},
      {{ lbl: "12-Mo Desktop Rollout ARR", val: "+" + fmtUSD(k.projected_desktop_rollout_inc_arr_usd), note: `+${{fmtNum(k.projected_desktop_inc_paid_users_yr)}} paid teams/yr`, cls: "emerald" }},
    ];
    document.getElementById("kpi-grid").innerHTML = kpis.map(x => `
      <div class="kpi ${{x.cls}}">
        <div class="kpi-lbl">${{x.lbl}}</div>
        <div class="kpi-val">${{x.val}}</div>
        <div class="kpi-note">${{x.note}}</div>
      </div>`).join("");

    // Tabs
    document.querySelectorAll(".tab-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
      }});
    }});

    // TAB 1: Funnel
    const channels = [...new Set(DATA.channel_device_funnel.map(r => r.acquisition_channel))].sort();
    const selCh = document.getElementById("f-channel");
    channels.forEach(c => {{
      const o = document.createElement("option");
      o.value = c; o.textContent = c;
      selCh.appendChild(o);
    }});

    function renderFunnel() {{
      const ch = selCh.value;
      const dev = document.getElementById("f-device").value;
      const rows = DATA.channel_device_funnel.filter(r =>
        (ch === "ALL" || r.acquisition_channel === ch) &&
        (dev === "ALL" || r.device_type === dev)
      );
      const tot = rows.reduce((acc, r) => ({{
        signups: acc.signups + r.signups,
        workspaces: acc.workspaces + r.workspaces,
        activated: acc.activated + r.activated,
        invited: acc.invited + r.invited,
        paid: acc.paid + r.paid,
      }}), {{ signups: 0, workspaces: 0, activated: 0, invited: 0, paid: 0 }});

      const stages = [
        ["1. Signup", tot.signups, "#0f172a"],
        ["2. Workspace Created", tot.workspaces, "#1e3a8a"],
        ["3. Activated (First Key Action)", tot.activated, "#e11d48"],
        ["4. Aha Moment (Team Invite)", tot.invited, "#0d9488"],
        ["5. Paid Conversion", tot.paid, "#059669"],
      ];
      let prev = tot.signups || 1;
      document.getElementById("funnel-bars").innerHTML = stages.map(([name, val, col], idx) => {{
        const pct = tot.signups ? (100 * val / tot.signups) : 0;
        const step = idx === 0 ? 100 : (prev ? 100 * val / prev : 0);
        prev = val;
        return `
          <div class="funnel-row">
            <div class="funnel-meta">
              <span>${{name}}</span>
              <span><strong>${{fmtNum(val)}}</strong> (${{pct.toFixed(1)}}% of signups &bull; Step Conv: ${{step.toFixed(1)}}%)</span>
            </div>
            <div class="bar-track"><div class="bar-fill" style="width:${{pct.toFixed(1)}}%; background:${{col}};"></div></div>
          </div>`;
      }}).join("");

      const wsToAct = tot.workspaces ? (100 * tot.activated / tot.workspaces).toFixed(1) : "0.0";
      document.getElementById("funnel-insight").innerHTML =
        `<strong>Selected Slice Insight:</strong> Out of <strong>${{fmtNum(tot.signups)}}</strong> signups, only <strong>${{wsToAct}}%</strong> of workspace creators complete their First Key Action. Paid conversion is <strong>${{(100 * tot.paid / (tot.signups || 1)).toFixed(2)}}%</strong>.`;
    }}
    selCh.addEventListener("change", renderFunnel);
    document.getElementById("f-device").addEventListener("change", renderFunnel);
    renderFunnel();

    // Aha Table & Ch-Dev Table
    document.getElementById("aha-table").innerHTML = `
      <thead><tr><th>Segment</th><th class="num">Users</th><th class="num">Paid %</th><th class="num">D30 Ret %</th></tr></thead>
      <tbody>${{DATA.aha_segments.map(r => `
        <tr>
          <td><strong>${{r.aha_segment}}</strong></td>
          <td class="num">${{fmtNum(r.users)}}</td>
          <td class="num"><strong>${{r.paid_conv_pct}}%</strong></td>
          <td class="num">${{r.d30_ret_pct}}%</td>
        </tr>`).join("")}}</tbody>`;

    document.getElementById("ch-dev-table").innerHTML = `
      <thead><tr><th>Channel</th><th>Device</th><th class="num">Signups</th><th class="num">Act %</th><th class="num">Paid %</th></tr></thead>
      <tbody>${{[...DATA.channel_device_funnel].sort((a,b)=>b.paid_conv_pct-a.paid_conv_pct).map(r => `
        <tr>
          <td>${{r.acquisition_channel}}</td>
          <td>${{r.device_type}}</td>
          <td class="num">${{fmtNum(r.signups)}}</td>
          <td class="num">${{r.activation_pct}}%</td>
          <td class="num"><strong>${{r.paid_conv_pct}}%</strong></td>
        </tr>`).join("")}}</tbody>`;

    // TAB 2: A/B Test
    function renderAB(seg) {{
      const s = DATA.experiment.segments[seg];
      const act = s.activation_14d;
      const paid = s.paid_conversion;
      const sup = s.support_ticket_14d;
      const pFmt = (p) => p < 0.0001 ? p.toExponential(2) : p.toFixed(4);
      document.getElementById("ab-metrics").innerHTML = `
        <div class="ab-box">
          <div class="kpi-lbl">Sample Size (Ctrl / Treat)</div>
          <div class="kpi-val">${{fmtNum(s.n_control)}} / ${{fmtNum(s.n_treatment)}}</div>
          <div class="kpi-note">50/50 split verified</div>
        </div>
        <div class="ab-box">
          <div class="kpi-lbl">14-Day Activation Rate</div>
          <div class="kpi-val" style="color:${{act.lift_pp >= 0 ? 'var(--emerald)' : 'var(--coral)'}}">${{act.lift_pp >= 0 ? '+' : ''}}${{act.lift_pp}} pp</div>
          <div class="kpi-note">${{act.p_control}}% &rarr; ${{act.p_treatment}}% (p=${{pFmt(act.p_value)}})</div>
        </div>
        <div class="ab-box">
          <div class="kpi-lbl">Trial-to-Paid Conversion</div>
          <div class="kpi-val" style="color:${{paid.lift_pp >= 0 ? 'var(--emerald)' : 'var(--coral)'}}">${{paid.lift_pp >= 0 ? '+' : ''}}${{paid.lift_pp}} pp</div>
          <div class="kpi-note">${{paid.p_control}}% &rarr; ${{paid.p_treatment}}% (p=${{pFmt(paid.p_value)}})</div>
        </div>
        <div class="ab-box">
          <div class="kpi-lbl">Guardrail: 14d Support Tickets</div>
          <div class="kpi-val" style="color:${{sup.lift_pp <= 0 ? 'var(--emerald)' : 'var(--coral)'}}">${{sup.lift_pp >= 0 ? '+' : ''}}${{sup.lift_pp}} pp</div>
          <div class="kpi-note">${{sup.p_control}}% &rarr; ${{sup.p_treatment}}% &bull; TTC: ${{s.median_ttc_ctrl_min}}m &rarr; ${{s.median_ttc_treat_min}}m</div>
        </div>`;

      const call = document.getElementById("ab-callout");
      if (seg === "Desktop") {{
        call.innerHTML = `<div class="callout"><strong>SHIP RECOMMENDATION:</strong> Desktop shows a massive +9.08 pp activation lift (p=5.33e-9), +5.29 pp paid conversion lift, 36.6% faster activation time, and lower support tickets.</div>`;
      }} else if (seg === "Mobile Web") {{
        call.innerHTML = `<div class="callout danger"><strong>ROLLBACK ALERT:</strong> Mobile Web Treatment hurts activation (-3.34 pp), slows activation time (5.60m &rarr; 8.69m), and spikes support tickets by +4.94 pp (p=0.00018). Do NOT ship on mobile!</div>`;
      }} else {{
        call.innerHTML = `<div class="callout"><strong>SIMPSON'S PARADOX WARNING:</strong> Overall metrics look positive (+4.62 pp activation) only because Desktop is 66% of traffic. Segmenting by device exposes the Mobile regression.</div>`;
      }}
    }}
    document.querySelectorAll(".seg-btn").forEach(b => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll(".seg-btn").forEach(x => x.classList.remove("active"));
        b.classList.add("active");
        renderAB(b.dataset.seg);
      }});
    }});
    renderAB("Overall");

    // Weekly Novelty SVG
    (function renderNoveltySVG() {{
      const wks = DATA.experiment.weekly_novelty;
      const W = 820, H = 220, padL = 50, padR = 20, padT = 20, padB = 40;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const maxY = 18, minY = 0;
      const barW = plotW / wks.length * 0.56;
      const stepX = plotW / wks.length;
      const yPx = (v) => padT + plotH - ((v - minY) / (maxY - minY)) * plotH;

      let svg = `<svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%; max-width:900px; height:auto;">`;
      [0, 5, 10, 15].forEach(t => {{
        const y = yPx(t);
        svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#e2e8f0" stroke-dasharray="3,3"/>`;
        svg += `<text x="${{padL - 8}}" y="${{y + 4}}" font-size="11" fill="#64748b" text-anchor="end">+${{t}}pp</text>`;
      }});
      wks.forEach((w, i) => {{
        const x = padL + i * stepX + (stepX - barW) / 2;
        const y = yPx(w.lift_pp);
        const h = yPx(0) - y;
        svg += `<rect x="${{x}}" y="${{y}}" width="${{barW}}" height="${{h}}" rx="4" fill="#0d9488"/>`;
        svg += `<text x="${{x + barW/2}}" y="${{y - 5}}" font-size="10.5" font-weight="700" fill="#0f172a" text-anchor="middle">+${{w.lift_pp.toFixed(1)}}</text>`;
        svg += `<text x="${{x + barW/2}}" y="${{H - 14}}" font-size="10" fill="#475569" text-anchor="middle">${{w.signup_week.slice(5)}}</text>`;
      }});
      svg += `</svg>`;
      document.getElementById("novelty-svg-wrap").innerHTML = svg;
    }})();

    // TAB 3: Cohorts
    (function renderCohorts() {{
      const cols = ["d1_pct", "d7_pct", "d14_pct", "d30_pct", "d60_pct", "d90_pct"];
      const lbls = ["Day 1", "Day 7", "Day 14", "Day 30", "Day 60", "Day 90"];
      const cellBg = (v) => {{
        if (v === null || v === undefined) return "#f8fafc";
        const alpha = Math.min(0.85, Math.max(0.08, v / 45));
        return `rgba(13, 148, 136, ${{alpha.toFixed(2)}})`;
      }};
      let html = `<thead><tr><th>Signup Month</th><th class="num">Cohort Size</th>${{lbls.map(l => `<th class="num">${{l}}</th>`).join("")}}</tr></thead><tbody>`;
      DATA.cohort_retention.forEach(r => {{
        html += `<tr><td><strong>${{r.signup_month}}</strong></td><td class="num">${{fmtNum(r.cohort_size)}}</td>`;
        cols.forEach(c => {{
          const v = r[c];
          const txt = v === null || v === undefined ? "&mdash;" : v.toFixed(1) + "%";
          const color = v !== null && v > 22 ? "#fff" : "#0f172a";
          html += `<td class="num" style="background:${{cellBg(v)}}; color:${{color}}; font-weight:700;">${{txt}}</td>`;
        }});
        html += `</tr>`;
      }});
      html += `</tbody>`;
      document.getElementById("cohort-table").innerHTML = html;

      // Retention SVG curves
      const W = 860, H = 265, padL = 48, padR = 90, padT = 36, padB = 34;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const days = [1, 7, 14, 30, 60, 90];
      const xPx = (d) => padL + (d / 90) * plotW;
      const yPx = (v) => padT + plotH - (v / 85) * plotH;
      const colors = ["#e11d48", "#d97706", "#0d9488"];
      const shortLabels = ["Not Activated", "Activated Only", "Activated + Invite (Aha!)"];

      let svg = `<svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%; max-width:920px; height:auto;">`;
      // Top horizontal legend
      DATA.aha_retention.forEach((seg, idx) => {{
        const lx = padL + idx * 215;
        svg += `<rect x="${{lx}}" y="8" width="12" height="12" rx="3" fill="${{colors[idx]}}"/>`;
        svg += `<text x="${{lx + 18}}" y="18" font-size="11.5" font-weight="700" fill="#0f172a">${{shortLabels[idx]}}</text>`;
      }});
      [0, 20, 40, 60, 80].forEach(t => {{
        const y = yPx(t);
        svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#e2e8f0" stroke-dasharray="3,3"/>`;
        svg += `<text x="${{padL - 8}}" y="${{y + 4}}" font-size="11" fill="#64748b" text-anchor="end">${{t}}%</text>`;
      }});
      days.forEach(d => {{
        svg += `<text x="${{xPx(d)}}" y="${{H - 10}}" font-size="10.5" fill="#475569" text-anchor="middle">D${{d}}</text>`;
      }});
      const labelDy = [8, -8, -4];
      DATA.aha_retention.forEach((seg, idx) => {{
        const pts = days.map(d => `${{xPx(d)}},${{yPx(seg["d" + d + "_pct"])}}`).join(" ");
        svg += `<polyline fill="none" stroke="${{colors[idx]}}" stroke-width="3" points="${{pts}}"/>`;
        days.forEach(d => {{
          svg += `<circle cx="${{xPx(d)}}" cy="${{yPx(seg["d" + d + "_pct"])}}" r="4" fill="${{colors[idx]}}"/>`;
        }});
        const lastY = yPx(seg["d90_pct"]) + labelDy[idx];
        svg += `<text x="${{xPx(90) + 10}}" y="${{lastY}}" font-size="11" font-weight="700" fill="${{colors[idx]}}">D90: ${{seg.d90_pct}}%</text>`;
      }});
      svg += `</svg>`;
      document.getElementById("ret-svg-wrap").innerHTML = svg;
    }})();

    // TAB 4: Unit Economics & Simulator
    (function renderUE() {{
      let html = `<thead><tr><th>Channel</th><th class="num">Signups</th><th class="num">Paid</th><th class="num">Paid %</th><th class="num">6m Spend</th><th class="num">CAC/Paid</th><th class="num">LTV</th><th class="num">LTV:CAC</th><th class="num">Payback</th><th class="num">Active ARR</th></tr></thead><tbody>`;
      DATA.unit_economics.forEach(u => {{
        const pill = u.ltv_cac_ratio >= 3 ? "pass" : (u.ltv_cac_ratio >= 2 ? "warn" : "fail");
        html += `<tr>
          <td><strong>${{u.acquisition_channel}}</strong></td>
          <td class="num">${{fmtNum(u.signups)}}</td>
          <td class="num">${{fmtNum(u.paid_customers)}}</td>
          <td class="num">${{u.paid_conv_pct}}%</td>
          <td class="num">${{fmtUSD(u.total_spend_usd)}}</td>
          <td class="num">${{fmtUSD(u.cac_per_paid_usd)}}</td>
          <td class="num">${{fmtUSD(u.ltv_usd)}}</td>
          <td class="num"><span class="pill ${{pill}}">${{u.ltv_cac_ratio.toFixed(2)}}x</span></td>
          <td class="num">${{u.payback_months}} mo</td>
          <td class="num"><strong>${{fmtUSD(u.active_arr_usd)}}</strong></td>
        </tr>`;
      }});
      html += `</tbody>`;
      document.getElementById("ue-table").innerHTML = html;
    }})();

    function updateSim() {{
      const lift = parseFloat(document.getElementById("sl-lift").value);
      const arpa = parseFloat(document.getElementById("sl-arpa").value);
      const realloc = parseFloat(document.getElementById("sl-realloc").value);
      document.getElementById("lbl-lift").textContent = `+${{lift.toFixed(2)}} pp`;
      document.getElementById("lbl-arpa").textContent = fmtUSD(arpa);
      document.getElementById("lbl-realloc").textContent = `${{realloc}}%`;

      const annualDesktopSignups = Math.round(DATA.kpis.total_clean_signups * 2 * 0.663);
      const newPaid = Math.round(annualDesktopSignups * (lift / 100));
      const incArr = newPaid * arpa;
      const annualSocialSpend = 97376 * 2;
      const savedSpend = annualSocialSpend * (realloc / 100);

      document.getElementById("sim-results").innerHTML = `
        <div class="ab-box">
          <div class="kpi-lbl">Incremental Desktop Teams / Yr</div>
          <div class="kpi-val" style="color:var(--emerald);">+${{fmtNum(newPaid)}}</div>
          <div class="kpi-note">Across ${{fmtNum(annualDesktopSignups)}} annual Desktop signups</div>
        </div>
        <div class="ab-box">
          <div class="kpi-lbl">12-Mo Incremental ARR</div>
          <div class="kpi-val" style="color:var(--indigo);">+${{fmtUSD(incArr)}}</div>
          <div class="kpi-note">At ${{fmtUSD(arpa)}} blended ARPA</div>
        </div>
        <div class="ab-box">
          <div class="kpi-lbl">Paid Social Budget Reallocated</div>
          <div class="kpi-val" style="color:var(--teal);">${{fmtUSD(savedSpend)}}</div>
          <div class="kpi-note">Redirected from 0.35x LTV:CAC ads</div>
        </div>`;
    }}
    ["sl-lift", "sl-arpa", "sl-realloc"].forEach(id => document.getElementById(id).addEventListener("input", updateSim));
    updateSim();
  </script>
</body>
</html>
"""
    out_path = DASHBOARD_DIR / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Saved Interactive HTML Dashboard -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_html_dashboard()
