"""Generate a 10-slide Executive & Stakeholder RCA Presentation (.pptx).

Produces deliverables/Telecom_ISP_Systems_RCA_Deck.pptx covering Business/Financial/
Operations systems findings, probable root causes, proposed systems solutions,
3-year Business Case ROI, and QlikView/Qlik Sense deployment architecture.
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

from src.config import CHARTS_DIR, DATA_PROCESSED_DIR, DELIVERABLES_DIR

C_NAVY = RGBColor(0x0F, 0x17, 0x2A)
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_QLIK = RGBColor(0x00, 0x98, 0x45)
C_CORAL = RGBColor(0xE1, 0x1D, 0x48)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def _header(slide, title: str, kicker: str, num: int) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_QLIK; bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.2), Inches(12.2), Inches(0.85))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]; p0.text = kicker.upper(); p0.font.size = Pt(9.5); p0.font.bold = True; p0.font.color.rgb = C_QLIK
    p1 = tf.add_paragraph(); p1.text = title; p1.font.size = Pt(19.5); p1.font.bold = True; p1.font.color.rgb = C_NAVY

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"Telecom / ISP Business, Financial & Operations Systems Analytics  |  SQL + Qlik Ecosystem  |  Slide {num}"
    fp.font.size = Pt(8.5); fp.font.color.rgb = C_SLATE


def _kpi(slide, left: float, top: float, width: float, height: float, lbl: str, val: str, sub: str, accent: RGBColor) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid(); card.fill.fore_color.rgb = C_LIGHT; card.line.color.rgb = C_BORDER; card.line.width = Pt(1)
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height))
    strip.fill.solid(); strip.fill.fore_color.rgb = accent; strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.28), Inches(height - 0.2))
    tf = tb.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = lbl; p1.font.size = Pt(9); p1.font.bold = True; p1.font.color.rgb = C_SLATE
    p2 = tf.add_paragraph(); p2.text = val; p2.font.size = Pt(21); p2.font.bold = True; p2.font.color.rgb = C_NAVY; p2.space_before = Pt(3)
    p3 = tf.add_paragraph(); p3.text = sub; p3.font.size = Pt(8.8); p3.font.color.rgb = accent; p3.space_before = Pt(2)


def _bullets(slide, left: float, top: float, width: float, height: float, heading: str, bullets: list[str], fill: RGBColor = C_LIGHT) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid(); box.fill.fore_color.rgb = fill; box.line.color.rgb = C_BORDER; box.line.width = Pt(1)
    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.15), Inches(width - 0.4), Inches(height - 0.3))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]; p0.text = heading; p0.font.size = Pt(12); p0.font.bold = True; p0.font.color.rgb = C_NAVY
    for b in bullets:
        p = tf.add_paragraph(); p.text = f"•  {b}"; p.font.size = Pt(10.2); p.font.color.rgb = C_SLATE; p.space_before = Pt(6)


def build_pptx_deck() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    k = s["kpis"]
    bc = s["business_case"]

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid(); bg.fill.fore_color.rgb = C_NAVY; bg.line.fill.background()
    acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.65), Inches(1.4), Inches(0.08))
    acc.fill.solid(); acc.fill.fore_color.rgb = C_QLIK; acc.line.fill.background()
    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.95), Inches(11.4), Inches(3.8))
    tf = tb.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = "TELECOM / ISP  |  BUSINESS, FINANCIAL & OPERATIONS SYSTEMS ANALYTICS"
    p1.font.size = Pt(12); p1.font.bold = True; p1.font.color.rgb = C_QLIK
    p2 = tf.add_paragraph(); p2.text = "Billing Leakage, Network SLA & Churn\nRoot-Cause Analysis & Business Case"
    p2.font.size = Pt(34); p2.font.bold = True; p2.font.color.rgb = C_WHITE; p2.space_before = Pt(12)
    p3 = tf.add_paragraph()
    p3.text = f"SQL & Qlik Associative BI Case Study  |  {k['clean_subscribers']:,} Subscribers  |  ${k['active_arr_usd']:,.0f} Active ARR  |  258% 3-Year ROI"
    p3.font.size = Pt(14); p3.font.color.rgb = C_BORDER; p3.space_before = Pt(18)

    # Slide 2: Executive Summary (SCR)
    s2 = prs.slides.add_slide(blank)
    _header(s2, "Fixing 3 Systems Defects Recovers $442K/Yr (10-Mo Payback, 258% 3-Yr ROI)", "Executive Summary (SCR)", 2)
    _kpi(s2, 0.55, 1.25, 2.9, 1.25, "SUBSCRIBERS & ARR", f"{k['clean_subscribers']:,}", f"${k['active_arr_usd']/1e6:.2f}M Active ARR | {k['overall_churn_pct']}% Churn", C_BLUE)
    _kpi(s2, 3.65, 1.25, 2.9, 1.25, "CHURNED ARR LOST", f"${k['churned_arr_lost_usd']/1e6:.2f}M", f"{k['churned_subscribers']:,} churned accounts (6 mo)", C_CORAL)
    _kpi(s2, 6.75, 1.25, 2.9, 1.25, "PROPOSED CAPEX", f"${bc['total_capex_usd']:,.0f}", f"Plus ${bc['total_annual_opex_usd']:,.0f}/yr ongoing OpEx", C_AMBER)
    _kpi(s2, 9.85, 1.25, 2.9, 1.25, "3-YEAR NET VALUE", f"+${bc['three_yr_net_value_usd']:,.0f}", f"Payback: {bc['blended_payback_months']} mo ({bc['three_yr_roi_pct']}% ROI)", C_QLIK)

    _bullets(s2, 0.55, 2.75, 3.9, 4.1, "SITUATION", [
        "Evaluated 12,000 clean fiber/enterprise subscribers across 48 OLT nodes, 6 circles, 5,774 CRM tickets & 51,234 invoices.",
        "Net collected revenue reached $4.53M over 6 months across Consumer, SME, and Enterprise DIA plans.",
    ])
    _bullets(s2, 4.70, 2.75, 3.9, 4.1, "COMPLICATION (SYSTEMS DEFECTS)", [
        "RC1: Billing starts at Order Date instead of ONT_Provisioned -> 5.47x billing disputes & 2.22x churn on >72h installs.",
        "RC2: Top 8 congested nodes (16.7%) drive 72.9% of downtime + 100% of duplicate CRM/billing credit leakage.",
        "RC3: Repeat P1/P2 tickets (<=30d) drive 32.1% churn (3.76x baseline).",
    ])
    _bullets(s2, 8.85, 2.75, 3.9, 4.1, "RESOLUTION (BUSINESS CASE)", [
        "1. Sync billing trigger to ONT_Provisioned ($85K CapEx -> 3.7-mo payback).",
        "2. CRM-Billing duplicate-credit lock + Top-8 node upgrade ($240K CapEx).",
        "3. Deploy Qlik Associative Ops & Churn Early-Warning App ($45K CapEx -> $442K/yr total net benefit).",
    ])

    # Slide 3: Data Hygiene & SQL Reconciliation
    s3 = prs.slides.add_slide(blank)
    _header(s3, "SQL Window-Function Hygiene Pipeline Reconciles 100% Across 4 Operational Tables", "Systems Integration & Data Integrity", 3)
    _bullets(s3, 0.55, 1.3, 6.0, 5.4, "Operational Ingestion Anomalies Remediated", [
        "Subscribers (12,405 -> 12,000): Removed 145 order webhook retries via ROW_NUMBER() and 260 internal NOC probe accounts.",
        "Network Incidents (2,623 -> 2,443): Deduplicated 180 SNMP alert storms (<=120s on same node + root cause) via LAG().",
        "CRM Support Tickets (6,377 -> 5,774): Filtered 110 test tickets, normalized category casing, removed 493 duplicate escalations.",
        "Billing Ledger (51,844 -> 51,234): Deduplicated 460 payment-retry invoice rows (1 canonical invoice per subscriber-month).",
    ])
    _bullets(s3, 6.8, 1.3, 5.95, 5.4, "Complex SQL Portfolio Techniques Used", [
        "6-Table Multi-Join Scorecard linking Subscribers, Plans, Nodes, Incidents, Tickets, and Billing Ledger.",
        "RANK() & DENSE_RANK() OVER (PARTITION BY circle ORDER BY downtime_hrs DESC) to isolate Top 8 bottleneck OLT nodes.",
        "LAG() 30-day rolling P1/P2 ticket velocity detection to flag silent Enterprise/SME churn risks.",
        "ROW_NUMBER() ORDER BY created_at DESC to isolate the exact final support ticket prior to cancellation.",
    ])

    # Slide 4: RC1 Provisioning-to-Billing Sync Defect
    s4 = prs.slides.add_slide(blank)
    _header(s4, "RC1: Order-Date Billing Bug Drives 5.47x Disputes & $488K Churned ARR on Delayed Installs", "Root Cause #1 — Order vs. Billing Systems Gap", 4)
    s4.shapes.add_picture(str(CHARTS_DIR / "01_rc1_provisioning_sync_defect.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _bullets(s4, 0.55, 6.18, 12.2, 0.85, "Proposed System Fix", [
        "Modify OMS -> Billing API integration so billing activates strictly on ONT_Provisioned event ($85K CapEx; eliminates $42.8K/6mo premature overcharges & saves $278.7K/yr net)."
    ])

    # Slide 5: RC2 Network Node Pareto & Duplicate Credit Leakage
    s5 = prs.slides.add_slide(blank)
    _header(s5, "RC2: 8 Hotspot Nodes (16.7%) Drive 72.9% of Downtime & 100% of Duplicate Credit Leakage", "Root Cause #2 — Network Capacity & CRM/Billing Disconnect", 5)
    s5.shapes.add_picture(str(CHARTS_DIR / "02_rc2_node_sla_pareto.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _bullets(s5, 0.55, 6.18, 12.2, 0.85, "Proposed System & CapEx Fix", [
        "Upgrade Top 8 Legacy-GPON-v1 nodes (Backhaul Congestion & OLT Power Fault = 66% of downtime) + enforce CRM-to-Billing credit validation lock ($240K CapEx -> $128K/yr net)."
    ])

    # Slide 6: RC3 Repeat Ticket Velocity
    s6 = prs.slides.add_slide(blank)
    _header(s6, "RC3: Subscribers With 2+ P1/P2 Tickets in 30 Days Churn at 32.1% (3.76x Baseline)", "Root Cause #3 — Reactive Support Escalation Gap", 6)
    s6.shapes.add_picture(str(CHARTS_DIR / "03_rc3_repeat_ticket_churn_and_reasons.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _bullets(s6, 0.55, 6.18, 12.2, 0.85, "Proposed Process & Qlik Fix", [
        "Deploy automated Qlik Repeat-Ticket Escalation Queue routing 2+ P1/P2 accounts within 30 days to Tier-2 NOC + Account Managers ($45K CapEx -> 134.9% 3-Yr ROI)."
    ])

    # Slide 7: Circle & Plan Financial Exposure
    s7 = prs.slides.add_slide(blank)
    _header(s7, "South Fiber & Metro North Lead Churn Losses; SME & Enterprise Represent 44% of Lost ARR", "Financial & Regional Exposure", 7)
    _bullets(s7, 0.55, 1.35, 5.95, 5.3, "Regional Circle Diagnostics", [
        "South Fiber: Highest churn at 11.51% ($227.8K lost ARR) and highest duplicate credit leak ($7,592 in 6 mo) driven by 3 hotspot nodes.",
        "East Corridor & Metro South: Highest provisioning delays (30.77% and 28.62% >72h) driving premature billing disputes.",
        "Central Hub: Benchmark healthy circle (7.62% churn, $0 duplicate credit leakage, zero hotspot OLT nodes).",
    ])
    _bullets(s7, 6.75, 1.35, 6.0, 5.3, "Plan Tier Vulnerability", [
        "SME Dedicated ($179 ARPU): Highest churn rate (10.16%) and #1 ARR loss ($268.5K lost).",
        "Enterprise DIA ($499 ARPU): Lower churn % (6.75%) but massive per-account revenue impact ($251.5K lost from just 42 churned logos).",
        "Consumer Home Fiber 100/300 & Gigabit Pro account for $665.1K lost ARR combined.",
    ])

    # Slide 8: 3-Year Business Case ROI
    s8 = prs.slides.add_slide(blank)
    _header(s8, "Blended Program Delivers $442K/Yr Net Benefit, 10-Month Payback & +$956K 3-Yr Net Value", "Financial Business Case & Sensitivity", 8)
    s8.shapes.add_picture(str(CHARTS_DIR / "04_business_case_roi_bridge.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _bullets(s8, 0.55, 6.18, 12.2, 0.85, "Sensitivity Resilience", [
        "Even under conservative 75% benefit realization and +15% CapEx overrun, 3-Year Net Value remains strongly positive (+$457K+); Billing Sync alone pays back in 3.7 months."
    ])

    # Slide 9: QlikView / Qlik Sense Architecture
    s9 = prs.slides.add_slide(blank)
    _header(s9, "Qlik Associative Star Schema & 3-Sheet Reporting Architecture (Zero Synthetic Keys)", "Qlik Ecosystem Design & Deployment", 9)
    _bullets(s9, 0.55, 1.35, 5.95, 5.3, "Qlik Data Modeling Best Practices (01_qlik_load_script.qvs)", [
        "Clean Star Schema anchored on Subscribers (%SubscriberKey, %PlanKey, %NodeKey, %DateKey) with zero circular references.",
        "Mapping Load + ApplyMap for dimension enrichment and AutoNumber() composite keys to minimize RAM footprint.",
        "Dynamic Master Calendar autogenerated from Min/Max Order_Date with MonthID for dollar-sign Set Analysis.",
        "Ready for incremental QVD reload schedules in QlikView Server / Qlik Sense Enterprise.",
    ])
    _bullets(s9, 6.75, 1.35, 6.0, 5.3, "3-Sheet Production Qlik Application", [
        "Sheet 1 — Executive Financial & Churn Command Center (Net Collected, Leakage, Churned ARR, Circle Scorecard).",
        "Sheet 2 — Operations & Network SLA Root-Cause Explorer (Node Scatter Plot, Rank() Top 15 Table, Outage Root Causes).",
        "Sheet 3 — Billing Leakage & Repeat-Ticket Escalation Queue (Provisioning Buckets + Daily TAM At-Risk Action List).",
    ])

    # Slide 10: Implementation Roadmap
    s10 = prs.slides.add_slide(blank)
    _header(s10, "90-Day Systems Engineering, Network & Qlik Rollout Roadmap", "Stakeholder Execution Plan", 10)
    _bullets(s10, 0.55, 1.35, 3.9, 5.3, "Phase 1 (Days 1–30): Quick Financial Wins", [
        "Deploy OMS -> Billing ONT_Provisioned trigger fix (3.7-month payback).",
        "Run automated pro-rata credit reconciliation for active >72h delayed accounts.",
        "Launch Qlik Sheet 3 Repeat-Ticket Escalation Queue for SME & Enterprise.",
    ])
    _bullets(s10, 4.70, 1.35, 3.9, 5.3, "Phase 2 (Days 31–60): CRM-Billing Lock & Qlik Go-Live", [
        "Enforce CRM-to-Billing API validation preventing duplicate manual + auto SLA credits.",
        "Publish full 3-sheet QlikView / Qlik Sense Executive & Ops App with daily QVD refresh.",
        "Train Regional Circle Ops Managers & Finance teams on Set Analysis KPIs.",
    ])
    _bullets(s10, 8.85, 1.35, 3.9, 5.3, "Phase 3 (Days 61–90): Node CapEx & Audit", [
        "Execute hardware/power/backhaul upgrades on Top 8 Hotspot OLT nodes (South Fiber & Metro North first).",
        "Validate post-fix SLA breach drop (<3%) and 90-day churn stabilization in Qlik.",
        "Conduct 90-day Business Case Benefit Realization Sign-off with Finance.",
    ])

    out_path = DELIVERABLES_DIR / "Telecom_ISP_Systems_RCA_Deck.pptx"
    prs.save(out_path)
    print(f"Saved Telecom PPTX Deck -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_pptx_deck()
