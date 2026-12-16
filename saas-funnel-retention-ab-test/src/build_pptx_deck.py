"""Generate a 9-slide executive consulting PowerPoint deck (SCR + Action Titles).

Produces deliverables/PulseFlow_Growth_and_AB_Readout_Deck.pptx summarizing
telemetry hygiene, PLG funnel bottlenecks, cohort retention, EXP-2025-04 A/B test
Simpson's Paradox readout, channel LTV:CAC economics, and 90-day roadmap.
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from src.config import CHARTS_DIR, DATA_PROCESSED_DIR, DELIVERABLES_DIR

C_NAVY = RGBColor(0x0F, 0x17, 0x2A)
C_BLUE = RGBColor(0x1E, 0x3A, 0x8A)
C_INDIGO = RGBColor(0x4F, 0x46, 0xE5)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_CORAL = RGBColor(0xE1, 0x1D, 0x48)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def _add_header(slide, title: str, kicker: str, slide_num: int) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_INDIGO
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p_k = tf.paragraphs[0]
    p_k.text = kicker.upper()
    p_k.font.size = Pt(9.5)
    p_k.font.bold = True
    p_k.font.color.rgb = C_INDIGO

    p_t = tf.add_paragraph()
    p_t.text = title
    p_t.font.size = Pt(20)
    p_t.font.bold = True
    p_t.font.color.rgb = C_NAVY

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"PulseFlow SaaS Analytics  |  Product Funnel, Retention & EXP-2025-04 Readout  |  Slide {slide_num}"
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = C_SLATE


def _add_kpi_card(slide, left: float, top: float, width: float, height: float, label: str, val: str, sub: str, accent: RGBColor) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = C_LIGHT
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.28), Inches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.size = Pt(9.5)
    p1.font.bold = True
    p1.font.color.rgb = C_SLATE

    p2 = tf.add_paragraph()
    p2.text = val
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = C_NAVY
    p2.space_before = Pt(3)

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.size = Pt(9)
    p3.font.color.rgb = accent
    p3.space_before = Pt(2)


def _add_bullets(slide, left: float, top: float, width: float, height: float, heading: str, bullets: list[str], fill_color: RGBColor = C_LIGHT) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = C_BORDER
    box.line.width = Pt(1)

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.15), Inches(width - 0.4), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.size = Pt(12.5)
    p0.font.bold = True
    p0.font.color.rgb = C_NAVY

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(10.5)
        p.font.color.rgb = C_SLATE
        p.space_before = Pt(6)


def build_pptx_deck() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    kpis = s["kpis"]
    exp_d = s["experiment"]["segments"]["Desktop"]
    exp_m = s["experiment"]["segments"]["Mobile Web"]
    exp_o = s["experiment"]["segments"]["Overall"]

    # ------------------------------------------------------------------
    # Slide 1: Cover
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_NAVY
    bg.line.fill.background()

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(1.4), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = C_TEAL
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.4), Inches(3.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "PULSEFLOW SAAS  |  PRODUCT & GROWTH ANALYTICS"
    p1.font.size = Pt(12)
    p1.font.bold = True
    p1.font.color.rgb = C_TEAL

    p2 = tf.add_paragraph()
    p2.text = "PLG Funnel Diagnostics, Cohort Retention &\nEXP-2025-04 A/B Experiment Readout"
    p2.font.size = Pt(34)
    p2.font.bold = True
    p2.font.color.rgb = C_WHITE
    p2.space_before = Pt(12)

    p3 = tf.add_paragraph()
    p3.text = (
        f"Evaluating {kpis['total_clean_signups']:,} clean signups, 39,127 product events, "
        f"6,262 A/B test assignments, and ${kpis['active_arr_usd']:,.0f} Active ARR"
    )
    p3.font.size = Pt(14)
    p3.font.color.rgb = C_BORDER
    p3.space_before = Pt(18)

    # ------------------------------------------------------------------
    # Slide 2: Executive Summary (SCR)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "Ship Desktop Onboarding (+$1.21M ARR), Hold Mobile & Cut Paid Social Burn", "Executive Summary (SCR Framework)", 2)

    _add_kpi_card(s2, 0.55, 1.25, 2.9, 1.25, "CLEAN SIGNUPS (6 MO)", f"{kpis['total_clean_signups']:,}", "18,095 raw -> 895 bots/dups removed", C_INDIGO)
    _add_kpi_card(s2, 3.65, 1.25, 2.9, 1.25, "OVERALL PAID CONV.", f"{kpis['overall_paid_conv_pct']:.2f}%", f"{kpis['paid_customers']:,} paid teams | ${kpis['active_arr_usd']:,.0f} ARR", C_TEAL)
    _add_kpi_card(s2, 6.75, 1.25, 2.9, 1.25, "DESKTOP A/B LIFT (ACT.)", f"+{exp_d['activation_14d']['lift_pp']:.2f} pp", f"Paid +{exp_d['paid_conversion']['lift_pp']:.2f} pp (p < 0.0001)", C_TEAL)
    _add_kpi_card(s2, 9.85, 1.25, 2.9, 1.25, "PROJECTED 12M IMPACT", f"+${kpis['projected_desktop_rollout_inc_arr_usd']/1e6:.2f}M ARR", f"+{kpis['projected_desktop_inc_paid_users_yr']:,} Desktop teams/yr", C_INDIGO)

    _add_bullets(
        s2, 0.55, 2.75, 3.9, 4.1, "SITUATION",
        [
            "PulseFlow acquired 17,200 clean PLG signups (Jan–Jun 2025) generating $978.4K Active ARR across Starter, Pro, and Team tiers.",
            "Overall trial-to-paid conversion is 7.01%, heavily gated by early onboarding activation (39.45%).",
            "Experiment EXP-2025-04 tested a Guided Onboarding Checklist on 6,262 signups (Apr–May).",
        ],
    )
    _add_bullets(
        s2, 4.70, 2.75, 3.9, 4.1, "COMPLICATION",
        [
            "51.2% of workspace creators drop off before completing their First Key Action.",
            "Headline A/B lift (+4.62 pp) hides Simpson's Paradox: Desktop surges +9.08 pp, while Mobile Web drops -3.34 pp and spikes support tickets +4.94 pp.",
            "Paid Social consumes $97.4K (29% of acq. spend) for just 1.89% conversion and 0.35x LTV:CAC.",
        ],
    )
    _add_bullets(
        s2, 8.85, 2.75, 3.9, 4.1, "RESOLUTION",
        [
            "1. Ship EXP-2025-04 to Desktop immediately (+$1.21M projected incremental ARR over 12 months).",
            "2. Rollback Mobile Web checklist modal and ship responsive mobile quick-start before re-testing.",
            "3. Reallocate 70%+ of Paid Social budget into Product-Led Viral invite loops (29.3x LTV:CAC) & SEO (9.5x).",
        ],
    )

    # ------------------------------------------------------------------
    # Slide 3: Telemetry Data Hygiene & Pipeline Audit
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "SQL & Python Hygiene Pipeline Removed 8,852 Corrupted Telemetry & Billing Records", "Data Engineering & Quality Audit", 3)

    _add_bullets(
        s3, 0.55, 1.3, 5.9, 5.5, "Telemetry Anomalies Detected & Remediated",
        [
            "Users (18,095 -> 17,200): Dropped 115 webhook-retry duplicates via ROW_NUMBER() and filtered 780 QA/bot accounts (@internal-pulseflow.test, @botmail.dev).",
            "UTM Standardization: Normalized 239 messy acquisition strings (e.g., 'FB/IG Ads', 'PAID-SEARCH', 'SEO_Organic', NULLs) into 5 canonical channels.",
            "Events (47,147 -> 39,127): Purged 3,580 bot/orphan events, 240 pre-signup clock-skew events, and 4,200 SDK double-fire pings within <=10s using LAG().",
            "Billing (1,248 -> 1,206): Isolated 42 negative-MRR / refunded ledger reversals prior to ARR & LTV:CAC modeling.",
            "100% SQL-to-Python Reconciliation: Staging views in sql/01_schema_and_cleaning.sql match Python clean marts down to the exact row.",
        ],
    )
    _add_bullets(
        s3, 6.75, 1.3, 6.0, 5.5, "Why This Matters for Experiment & KPI Integrity",
        [
            "Bot assignments in experiments_raw (65 QA users) would distort SRM checks if not filtered pre-analysis.",
            "Without SDK double-fire deduplication, event counts inflate by +10.7% and artificially compress Time-to-Activate.",
            "Including refunded negative rows skews Paid Social churn and distorts Blended ARPA.",
            "Clean user_funnel_mart powers identical outputs across SQLite, Excel, PPTX, and the Live Web Dashboard.",
        ],
    )

    # ------------------------------------------------------------------
    # Slide 4: Funnel Bottleneck & Aha Moment
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "51% Drop Off Before First Key Action; 'Team Invite' Triples Paid Conversion", "PLG Funnel & Aha-Moment Analysis", 4)
    s4.shapes.add_picture(str(CHARTS_DIR / "01_plg_funnel_and_aha_multiplier.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _add_bullets(
        s4, 0.55, 6.18, 12.2, 0.85, "Key Takeaway",
        ["Users who reach 'Aha!' (Activated + Team Invite, n=3,412) convert at 27.40% vs. 8.03% for Activated-Only (z=20.87, p<1e-16) and retain 4.4x higher at Day 30 (18.05% vs. 4.12%)."],
    )

    # ------------------------------------------------------------------
    # Slide 5: Cohort Retention
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "Cohort Curves Stabilize Only When Users Cross the Activation + Invite Threshold", "Cohort Retention Analysis (Days 1–90)", 5)
    s5.shapes.add_picture(str(CHARTS_DIR / "02_cohort_retention_heatmap.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _add_bullets(
        s5, 0.55, 6.18, 12.2, 0.85, "Key Takeaway",
        ["Monthly retention is stable across Jan–Jun cohorts (~39% D1, ~17.5% D7, ~4.5% D30), proving retention leakage is structural—unactivated users churn by Day 14 (0.63% left)."],
    )

    # ------------------------------------------------------------------
    # Slide 6: A/B Test Simpson's Paradox
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    _add_header(s6, "EXP-2025-04 Passes SRM (p=0.38) but Reveals Simpson's Paradox Across Devices", "Experimentation Rigor & Guardrails", 6)
    s6.shapes.add_picture(str(CHARTS_DIR / "03_ab_test_simpsons_paradox.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _add_bullets(
        s6, 0.55, 6.18, 12.2, 0.85, "Statistical Readout",
        [
            f"Overall (+{exp_o['activation_14d']['lift_pp']:.2f} pp) hides opposite effects: Desktop +{exp_d['activation_14d']['lift_pp']:.2f} pp (p=5.3e-9, TTC 6.2->4.0m) vs. Mobile {exp_m['activation_14d']['lift_pp']:+.2f} pp & support +{exp_m['support_ticket_14d']['lift_pp']:.2f} pp (p=1.8e-4)."
        ],
    )

    # ------------------------------------------------------------------
    # Slide 7: Novelty Check & Rollout Decision
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "Desktop Lift Holds Steady Across 9 Weeks (No Novelty Decay) -> Ship Desktop Only", "Novelty Effect & Rollout Economics", 7)

    _add_bullets(
        s7, 0.55, 1.3, 6.0, 5.5, "Weekly Stability & Causal Confidence",
        [
            "Randomization Integrity (SRM): 3,096 Control vs. 3,166 Treatment (chi2 = 0.78, p = 0.376) — zero assignment bias.",
            "Zero Novelty Decay: Desktop weekly activation lift stays consistently positive across Weeks 1–9 (ranging +4.2 pp to +14.2 pp).",
            "Time-to-Value Compression: Median Desktop activation time drops 36.6% (6.23 mins -> 3.95 mins, Mann-Whitney p < 1e-60).",
            "Mobile Root Cause: Multi-panel onboarding modal overflows <430px viewports, delaying TTC (5.60 -> 8.69 mins) and triggering 63% more support tickets.",
        ],
    )
    _add_bullets(
        s7, 6.8, 1.3, 5.95, 5.5, "Commercial Rollout Impact (12 Months)",
        [
            "Annualized Desktop Signups: ~22,800 teams/year (66.3% of traffic).",
            f"Causal Paid Conversion Lift (Desktop): +{exp_d['paid_conversion']['lift_pp']:.2f} pp (7.14% -> 12.43%, p = 1.1e-8).",
            f"Incremental Paid Customers: +{kpis['projected_desktop_inc_paid_users_yr']:,} new paying teams / year.",
            f"Projected 12-Month Incremental ARR: +${kpis['projected_desktop_rollout_inc_arr_usd']:,.0f} at $1,001 blended ARPA.",
            "Avoiding Mobile Rollout prevents ~500+ excess support tickets/yr and protects Mobile trial conversion.",
        ],
        fill_color=RGBColor(0xEC, 0xFD, 0xF5),
    )

    # ------------------------------------------------------------------
    # Slide 8: Channel Unit Economics
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    _add_header(s8, "Paid Social Generates 0.35x LTV:CAC (26-Mo Payback); Viral & SEO Drive 69% of ARR", "Acquisition Unit Economics", 8)
    s8.shapes.add_picture(str(CHARTS_DIR / "04_channel_ltv_cac_matrix.png"), Inches(0.5), Inches(1.2), width=Inches(12.3))
    _add_bullets(
        s8, 0.55, 6.18, 12.2, 0.85, "Capital Reallocation Lever",
        ["Shifting 70% of Paid Social spend ($68K/6mo) into in-product viral referral incentives + SEO content boosts blended LTV:CAC and frees ~$136K/yr in wasted CAC."],
    )

    # ------------------------------------------------------------------
    # Slide 9: 90-Day Action Plan
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "90-Day Product, Growth & Marketing Execution Roadmap", "Actionable Recommendations", 9)

    _add_bullets(
        s9, 0.55, 1.35, 3.9, 5.3, "Days 1–30: Immediate Wins",
        [
            "Ship EXP-2025-04 Guided Checklist to 100% of Desktop traffic via feature flag.",
            "Disable checklist modal on Mobile Web (<768px) immediately to stop support ticket spike.",
            "Pause lowest-converting Paid Social ad sets (1.52% Mobile paid conv) and cap channel spend.",
        ],
    )
    _add_bullets(
        s9, 4.70, 1.35, 3.9, 5.3, "Days 31–60: Funnel & Mobile Fix",
        [
            "Redesign Mobile Web onboarding as a single-screen 1-tap template starter (no floating modal).",
            "Add 'Invite Teammate for Shared Workspace' prompt immediately after First Key Action to drive Aha! conversion (27.4%).",
            "Re-run Mobile A/B test (EXP-2025-07) with automated SRM & support-ticket alerts.",
        ],
    )
    _add_bullets(
        s9, 8.85, 1.35, 3.9, 5.3, "Days 61–90: Scale Unit Economics",
        [
            "Launch Viral Team-Invite incentive (free Pro trial extension when 2+ teammates join).",
            "Scale Paid Search high-intent keywords (2.55x LTV:CAC -> target >3.2x via Desktop checklist lift).",
            "Implement dbt automated data-quality assertions (bot filter, <=10s event dedup, refund ledger separation).",
        ],
    )

    out_path = DELIVERABLES_DIR / "PulseFlow_Growth_and_AB_Readout_Deck.pptx"
    prs.save(out_path)
    print(f"Saved executive PPTX deck -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_pptx_deck()
