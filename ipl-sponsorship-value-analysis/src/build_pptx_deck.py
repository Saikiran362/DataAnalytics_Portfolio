"""Build a 10-slide Nielsen Sports–style Executive Consulting Presentation:
deliverables/IPL_Sponsorship_Strategy_Deck.pptx
"""

from __future__ import annotations

import json
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from src.config import CHARTS_DIR, DATA_PROCESSED_DIR, DELIVERABLES_DIR

C_NAVY = RGBColor(0x0B, 0x1F, 0x3A)
C_DEEP_BLUE = RGBColor(0x14, 0x3A, 0x66)
C_TEAL = RGBColor(0x00, 0x8B, 0x8B)
C_EMERALD = RGBColor(0x10, 0xB9, 0x81)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_CORAL = RGBColor(0xD1, 0x49, 0x5B)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_TEXT = RGBColor(0x0F, 0x17, 0x2A)
C_LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_MUTED_LIGHT = RGBColor(0xCB, 0xD5, 0xE1)


def add_header_and_footer(slide, kicker: str, action_title: str, slide_num: int, total_slides: int = 10) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_TEAL
    bar.line.fill.background()

    # Kicker
    tb_k = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(10.0), Inches(0.28))
    tf_k = tb_k.text_frame
    tf_k.word_wrap = True
    tf_k.margin_left = tf_k.margin_top = tf_k.margin_right = tf_k.margin_bottom = 0
    p_k = tf_k.paragraphs[0]
    p_k.text = kicker.upper()
    p_k.font.name = "Calibri"
    p_k.font.size = Pt(10)
    p_k.font.bold = True
    p_k.font.color.rgb = C_TEAL

    # Action Title
    tb_t = slide.shapes.add_textbox(Inches(0.55), Inches(0.42), Inches(12.2), Inches(0.68))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = action_title
    p_t.font.name = "Calibri"
    p_t.font.size = Pt(20)
    p_t.font.bold = True
    p_t.font.color.rgb = C_NAVY

    # Thin divider line
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.12), Inches(12.23), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = C_BORDER
    div.line.fill.background()

    # Footer
    tb_f = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(11.0), Inches(0.25))
    tf_f = tb_f.text_frame
    tf_f.margin_left = tf_f.margin_top = 0
    p_f = tf_f.paragraphs[0]
    p_f.text = "IPL Sponsorship Value Analysis | Nielsen Sports-Style Commercial Valuation Model (TV + OTT + Social)"
    p_f.font.name = "Calibri"
    p_f.font.size = Pt(9)
    p_f.font.color.rgb = C_SLATE

    tb_n = slide.shapes.add_textbox(Inches(12.0), Inches(7.15), Inches(0.78), Inches(0.25))
    tf_n = tb_n.text_frame
    tf_n.margin_right = tf_n.margin_top = 0
    p_n = tf_n.paragraphs[0]
    p_n.text = f"{slide_num} / {total_slides}"
    p_n.alignment = PP_ALIGN.RIGHT
    p_n.font.name = "Calibri"
    p_n.font.size = Pt(9)
    p_n.font.bold = True
    p_n.font.color.rgb = C_NAVY


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    body_lines: list[str],
    accent_color: RGBColor = C_TEAL,
    bg_color: RGBColor = C_LIGHT_BG,
    title_size: int = 12,
    body_size: int = 10.5,
) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = bg_color
    box.line.color.rgb = C_BORDER
    box.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_color
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.28), Inches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Calibri"
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.color.rgb = C_NAVY
    p0.space_after = Pt(5)

    for line in body_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.name = "Calibri"
        p.font.size = Pt(body_size)
        p.font.color.rgb = C_TEXT
        p.space_after = Pt(3.5)


def add_kpi_box(slide, left: float, top: float, width: float, height: float, label: str, value: str, sub: str, accent: RGBColor = C_TEAL) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.06
    card.fill.solid()
    card.fill.fore_color.rgb = C_LIGHT_BG
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)

    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.06))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = accent
    top_bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + 0.12), Inches(width - 0.24), Inches(height - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = label.upper()
    p1.font.name = "Calibri"
    p1.font.size = Pt(9)
    p1.font.bold = True
    p1.font.color.rgb = C_SLATE

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = "Calibri"
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = C_NAVY
    p2.space_before = Pt(3)
    p2.space_after = Pt(2)

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(9)
    p3.font.color.rgb = C_SLATE


def main() -> None:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    sponsor_df = pd.read_csv(DATA_PROCESSED_DIR / "sponsor_valuation_summary.csv")
    asset_df = pd.read_csv(DATA_PROCESSED_DIR / "asset_tier_summary.csv")
    stats = json.loads((DATA_PROCESSED_DIR / "statistical_tests.json").read_text(encoding="utf-8"))
    pt = stats["portfolio_totals"]
    po = stats["playoff_vs_league_emv"]
    bd = stats["digital_bundle_vs_unbundled"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1: Cover Slide
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_NAVY
    bg.line.fill.background()

    accent_left = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    accent_left.fill.solid()
    accent_left.fill.fore_color.rgb = C_TEAL
    accent_left.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.95), Inches(1.55), Inches(11.3), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p_tag = tf.paragraphs[0]
    p_tag.text = "SPORTS CONSULTING & COMMERCIAL STRATEGY STUDY"
    p_tag.font.name = "Calibri"
    p_tag.font.size = Pt(13)
    p_tag.font.bold = True
    p_tag.font.color.rgb = C_EMERALD
    p_tag.space_after = Pt(14)

    p_main = tf.add_paragraph()
    p_main.text = "IPL Sponsorship Value Analysis:\nMaximizing Cross-Platform ROI & Rights Yield"
    p_main.font.name = "Calibri"
    p_main.font.size = Pt(36)
    p_main.font.bold = True
    p_main.font.color.rgb = C_WHITE
    p_main.space_after = Pt(18)

    p_sub = tf.add_paragraph()
    p_sub.text = (
        "A Nielsen Sports-style commercial valuation across Linear TV, OTT Streaming, Earned Social, and Fan Brand Lift\n"
        "Evaluating 28 Brand Contracts across 10 Franchises and 74 Season Matches"
    )
    p_sub.font.name = "Calibri"
    p_sub.font.size = Pt(15)
    p_sub.font.color.rgb = C_MUTED_LIGHT

    # Bottom metadata strip
    meta_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(5.75), Inches(11.4), Inches(0.95))
    meta_box.adjustments[0] = 0.08
    meta_box.fill.solid()
    meta_box.fill.fore_color.rgb = C_DEEP_BLUE
    meta_box.line.color.rgb = C_TEAL
    meta_box.line.width = Pt(1.2)
    mtf = meta_box.text_frame
    mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    mp = mtf.paragraphs[0]
    mp.alignment = PP_ALIGN.CENTER
    mp.text = (
        f"Portfolio Scope: ₹{pt['total_annual_spend_cr']:.1f} Cr Total Spend   |   "
        f"₹{pt['total_emv_cr']:.1f} Cr Delivered EMV   |   "
        f"{pt['portfolio_roi_multiple']:.2f}x Portfolio ROI   |   "
        f"₹{pt['weighted_blended_cpm_inr']:.1f} Blended CPM"
    )
    mp.font.name = "Calibri"
    mp.font.size = Pt(13)
    mp.font.bold = True
    mp.font.color.rgb = C_WHITE

    # -------------------------------------------------------------------------
    # SLIDE 2: Executive Summary (SCR Framing)
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s2,
        "Executive Summary | Situation – Complication – Resolution",
        f"IPL Sponsorship Generates ₹{pt['total_emv_cr']:.1f} Cr EMV ({pt['portfolio_roi_multiple']:.2f}x ROI), But Value Concentrates in Digital Bundles & Contenders",
        2,
    )

    add_kpi_box(s2, 0.55, 1.32, 2.9, 1.15, "Total Annual Rights Spend", f"₹{pt['total_annual_spend_cr']:.1f} Cr", f"{pt['total_contracts']} active brand contracts", C_NAVY)
    add_kpi_box(s2, 3.65, 1.32, 2.9, 1.15, "Total Equivalent Media Value", f"₹{pt['total_emv_cr']:.1f} Cr", f"+₹{pt['total_emv_cr'] - pt['total_annual_spend_cr']:.1f} Cr net surplus", C_TEAL)
    add_kpi_box(s2, 6.75, 1.32, 2.9, 1.15, "Portfolio ROI Multiple", f"{pt['portfolio_roi_multiple']:.2f}x", f"Median deal: {pt['median_roi_multiple']:.2f}x EMV/Fee", C_EMERALD)
    add_kpi_box(s2, 9.85, 1.32, 2.9, 1.15, "Weighted Blended CPM", f"₹{pt['weighted_blended_cpm_inr']:.1f}", f"Weighted CPE: ₹{pt['weighted_cpe_inr']:.1f}", C_AMBER)

    add_card(
        s2, 0.55, 2.75, 3.88, 4.1, "1. SITUATION",
        [
            "• Brand investment across the 10 IPL franchises totals ₹606.9 Cr across 6 inventory tiers from Jersey Front to Digital Branded Content.",
            "• Viewership has shifted to a dual-screen ecosystem where OTT streaming views (~50M+ per match) exceed linear TV reach.",
            "• Sponsors increasingly demand unified cross-platform attribution rather than raw on-screen logo seconds.",
        ],
        accent_color=C_NAVY,
        title_size=13,
        body_size=11,
    )
    add_card(
        s2, 4.72, 2.75, 3.88, 4.1, "2. COMPLICATION",
        [
            "• Legacy upfront pricing ignores clutter and playoff probability: 9 of 28 contracts return <1.35x ROI (mostly standalone Boundary LED & unbundled Legacy kits).",
            "• Boundary LED averages 5.4 competing brands in frame, depressing Quality Index to 18.3 and inflating Blended CPM to ₹132.",
            "• Unbundled physical deals miss high-intent digital fan conversion (8.7% intent lift vs. 11.3% when bundled).",
        ],
        accent_color=C_CORAL,
        title_size=13,
        body_size=11,
    )
    add_card(
        s2, 8.89, 2.75, 3.88, 4.1, "3. RESOLUTION",
        [
            "• Brands: Shift 20–25% of standalone kit/LED spend into Lead Arm Sleeve + Digital Content bundles on Challenger playoff contenders (SRH, RR, KKR).",
            "• Contracting: Replace flat upfront mega-fees with Playoff Performance Escalators (+118.2% EMV/match upside in knockouts).",
            "• Rights Holders: Package physical inventory with co-branded OTT/Social IP to unlock 15–20% renewal rate expansion.",
        ],
        accent_color=C_EMERALD,
        title_size=13,
        body_size=11,
    )

    # -------------------------------------------------------------------------
    # SLIDE 3: Methodology (Quality Index & EMV)
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s3,
        "Valuation Methodology | Nielsen Sports-Style Attribution",
        "Raw Exposure Seconds Are Adjusted via a 5-Factor Quality Index (QI) Before Cross-Platform EMV Valuation",
        3,
    )

    add_card(
        s3, 0.55, 1.38, 12.22, 1.45, "Step 1 — Quality Index (QI, 0–100 Scale): Discounting Raw Screen Time for Real Viewer Attention",
        [
            "QI = 100 × CLIP( Prominence Weight  ×  Visual Clarity Score  ×  Clutter Discount  ×  Live-Action Multiplier  ×  Match Leverage Factor )",
            "• Clutter Discount = 1 / (1 + 0.12 × (Brands_in_Frame - 1))   |   Live-Action Multiplier = 0.65 + 0.35 × Live_Play_Share   |   Leverage = 0.85 + 0.30 × Closeness + 0.15 (Playoffs)",
            "• Result: Principal Jersey Front averages QI 80.0 and Digital Content averages QI 79.2, whereas cluttered Boundary LED drops to QI 18.4.",
        ],
        accent_color=C_NAVY,
        title_size=12.5,
        body_size=10.5,
    )

    add_card(
        s3, 0.55, 3.05, 3.9, 2.35, "Step 2A — Linear TV EMV",
        [
            "Formula: (Raw TV Sec / 30) × (QI / 100) × ₹24.5L × (TV Reach / 35M)",
            "• Anchored to ₹24.5 Lakhs per 30-sec spot at 35M benchmark TV reach.",
            "• Captures broadcast scale across live play & high-closeness finishes.",
        ],
        accent_color=C_DEEP_BLUE,
    )
    add_card(
        s3, 4.71, 3.05, 3.9, 2.35, "Step 2B — OTT Digital EMV",
        [
            "Formula: (OTT Brand Impr. × (QI / 100) × ₹210 CPM) / 10,000",
            "• Values connected-TV & mobile streaming impressions at ₹210 CPM.",
            "• Digital-bundled deals receive +38% incremental OTT impression share.",
        ],
        accent_color=C_TEAL,
    )
    add_card(
        s3, 8.87, 3.05, 3.9, 2.35, "Step 2C — Social Earned EMV",
        [
            "Formula: (Social Engagements_k × ₹18 CPE) / 10,000",
            "• Quantifies fan-amplified likes, shares, reels & brand mentions.",
            "• Primary driver of Cost Per Engagement (CPE) & Gen-Z recall lift.",
        ],
        accent_color=C_AMBER,
    )

    add_card(
        s3, 0.55, 5.62, 12.22, 1.32, "Step 3 — Commercial Decision Thresholds & Brand Lift Validation",
        [
            "• High-ROI Bargain (≥ 2.00x EMV/Fee): Undervalued inventory; expand or lock multi-year renewal.   |   Fair Market Value (1.35x – 1.99x): In-line with market benchmarks.",
            "• Overpriced / Under-Leveraged (< 1.35x): Renegotiate fee downward, add digital rights, or reallocate budget. Validated against post-season Fan Recall & Purchase Intent Survey.",
        ],
        accent_color=C_EMERALD,
        title_size=12,
        body_size=10.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 4: Asset Tier Economics
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s4,
        "Asset Tier Valuation | Efficiency & Cost Per Thousand",
        "Digital Branded Content (4.02x ROI) & Lead Arm Sleeves (1.88x) Outperform Cluttered Boundary LED (0.91x)",
        4,
    )
    s4.shapes.add_picture(str(CHARTS_DIR / "01_roi_by_asset_tier.png"), Inches(0.45), Inches(1.25), width=Inches(8.35))

    add_card(
        s4, 9.0, 1.32, 3.8, 1.75, "1. Digital Content Leads Efficiency",
        [
            "• 4.02x avg ROI at just ₹4.7 Cr avg fee and ₹63 Blended CPM (lowest across all 6 tiers).",
            "• Near-zero clutter (1.3 brands) yields 79.2 QI & ₹10.8 CPE.",
        ],
        accent_color=C_EMERALD,
    )
    add_card(
        s4, 9.0, 3.25, 3.8, 1.75, "2. Lead Arm = Best On-Kit Value",
        [
            "• 1.88x avg ROI & 10.4% Purchase Intent Lift at ~1/4th the fee of Jersey Front (₹10.6 Cr vs ₹40.3 Cr).",
            "• Ideal anchor for challenger brands.",
        ],
        accent_color=C_TEAL,
    )
    add_card(
        s4, 9.0, 5.18, 3.8, 1.75, "3. Boundary LED Struggles Standalone",
        [
            "• 0.91x avg ROI & ₹132 CPM due to 5.4 competing perimeter brands & brief camera dwell.",
            "• Should only be bought as low-cost add-on.",
        ],
        accent_color=C_CORAL,
    )

    # -------------------------------------------------------------------------
    # SLIDE 5: Sponsor Value Matrix (Top Bargains vs Overpriced)
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s5,
        "Portfolio Diagnostics | Fee vs. Delivered EMV",
        "Wide ROI Dispersion (0.87x to 4.71x) Reveals Clear Mispricing Between High-Yield Bargains & Mega-Fee Deals",
        5,
    )
    s5.shapes.add_picture(str(CHARTS_DIR / "02_sponsor_value_matrix.png"), Inches(0.45), Inches(1.22), width=Inches(7.65))

    # Top Bargains & Overpriced summary table on right
    top4 = sponsor_df.head(4)
    bot4 = sponsor_df.tail(4).iloc[::-1]

    add_card(
        s5, 8.25, 1.28, 4.55, 2.75, "Top 4 High-ROI Bargains (≥ 2.9x)",
        [
            f"• {r['brand_name']} ({r['franchise_id']}, {r['asset_name'].split()[0]}): ₹{r['annual_fee_cr']:.1f} Cr → ₹{r['total_emv_cr']:.1f} Cr ({r['roi_multiple']:.2f}x)"
            for _, r in top4.iterrows()
        ],
        accent_color=C_EMERALD,
        body_size=10,
    )
    add_card(
        s5, 8.25, 4.2, 4.55, 2.75, "Bottom 4 Overpriced / Under-Leveraged (< 0.95x)",
        [
            f"• {r['brand_name']} ({r['franchise_id']}, {r['asset_name'].split()[0]}): ₹{r['annual_fee_cr']:.1f} Cr → ₹{r['total_emv_cr']:.1f} Cr ({r['roi_multiple']:.2f}x)"
            for _, r in bot4.iterrows()
        ],
        accent_color=C_CORAL,
        body_size=10,
    )

    # -------------------------------------------------------------------------
    # SLIDE 6: Cross-Platform EMV Composition
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s6,
        "Cross-Platform Attribution | TV + OTT + Social",
        "Linear TV Anchors Mega-Scale Awareness, While OTT & Social Drive High-Margin Engagement Surplus",
        6,
    )
    s6.shapes.add_picture(str(CHARTS_DIR / "03_platform_emv_breakdown.png"), Inches(0.45), Inches(1.25), width=Inches(8.55))

    add_card(
        s6, 9.15, 1.35, 3.65, 2.65, "Platform Contribution Insights",
        [
            "• Top principal kit deals (Campa Cola ₹84.6 Cr, Qatar Airways ₹82.2 Cr, My11Circle ₹79.3 Cr) rely on Linear TV for 70–80% of total EMV.",
            "• High-social franchises (RCB, KKR, MI, CSK) unlock ₹11–14 Cr in earned social EMV alone when activated digitally.",
        ],
        accent_color=C_NAVY,
    )
    add_card(
        s6, 9.15, 4.2, 3.65, 2.65, "Why Unbundled Deals Underperform",
        [
            "• Compare Campa Cola (SRH, Bundled: 2.92x ROI) vs. TVS Eurogrip (CSK, Unbundled: 0.92x ROI).",
            "• Without OTT/Social IP rights, sponsors pay full upfront kit fees while capturing <25% of potential digital media value.",
        ],
        accent_color=C_TEAL,
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: Playoff Uplift & Digital Bundling (Statistical Proof)
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s7,
        "Statistical Value Drivers | Hypothesis Testing",
        f"Playoffs (+{po['uplift_pct']:.1f}% EMV/Match) & Digital Bundling ({bd['bundled_mean_roi']:.2f}x vs {bd['unbundled_mean_roi']:.2f}x ROI) Are Proven Catalysts",
        7,
    )
    s7.shapes.add_picture(str(CHARTS_DIR / "05_playoff_uplift_distribution.png"), Inches(0.48), Inches(1.28), width=Inches(12.35))

    add_card(
        s7, 0.55, 5.72, 5.95, 1.25, "Playoff Stage Impact (Welch t = 3.67, p = 0.0006 | MW p < 0.0001)",
        [
            f"• Mean single-match sponsor EMV doubles from ₹{po['league_mean_cr']:.2f} Cr (League) to ₹{po['playoff_mean_cr']:.2f} Cr (Playoffs).",
            "• Qualifying adds 1–3 knockout games with ~70M TV reach & ~95M OTT views.",
        ],
        accent_color=C_TEAL,
        body_size=10,
    )
    add_card(
        s7, 6.8, 5.72, 5.95, 1.25, "Digital Bundling Impact (ROI p = 0.0064 | Intent Lift p = 0.0021)",
        [
            f"• Bundled deals cut CPE by 80% (₹44 vs ₹218) and raise Purchase Intent Lift from {bd['unbundled_mean_intent_lift_pct']:.1f}% to {bd['bundled_mean_intent_lift_pct']:.1f}%.",
            "• Confirms digital co-rights are the highest-leverage contract rider.",
        ],
        accent_color=C_EMERALD,
        body_size=10,
    )

    # -------------------------------------------------------------------------
    # SLIDE 8: Franchise Commercial Yield & Category Clutter
    # -------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s8,
        "Franchise Yield & Category Saturation",
        "Challenger Contenders (SRH 3.04x, RR 2.38x, KKR 2.27x) Out-Yield Mega-Brands; Crowded Categories Dilute Recall",
        8,
    )
    s8.shapes.add_picture(str(CHARTS_DIR / "04_franchise_reach_vs_yield.png"), Inches(0.45), Inches(1.28), width=Inches(6.25))
    s8.shapes.add_picture(str(CHARTS_DIR / "06_category_saturation_vs_brand_lift.png"), Inches(6.8), Inches(1.28), width=Inches(6.1))

    add_card(
        s8, 0.55, 4.95, 5.95, 1.95, "Franchise Selection Takeaway",
        [
            "• Legacy Mega-Brands (MI ₹98.0 Cr, CSK ₹97.5 Cr) command steep fee premiums that compress yield to 0.98x–1.09x in non-playoff seasons.",
            "• Challenger Contenders (SRH, RR, KKR) combine 45–55% lower fees with playoff depth, yielding ₹52–₹60 Blended CPM.",
        ],
        accent_color=C_TEAL,
    )
    add_card(
        s8, 6.8, 4.95, 5.95, 1.95, "Category Saturation Takeaway",
        [
            "• Fantasy Gaming (27.2% of league spend) & Fintech/Auto (5 brands each) face severe cross-team category clutter (negative recall slope r = -0.21).",
            "• Under-penetrated categories (FMCG 60.7% recall, Consumer Tech 60.0%) achieve standout brand lift & 2.3x–2.7x ROI.",
        ],
        accent_color=C_AMBER,
    )

    # -------------------------------------------------------------------------
    # SLIDE 9: Commercial Strategy for Brand Sponsors
    # -------------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s9,
        "Commercial Recommendations | Brand Sponsors",
        "Sponsor Playbook: Rebalance Mix to Digital-Bundled Sleeves & Tie 25% of Fees to Playoff Qualification",
        9,
    )

    add_card(
        s9, 0.55, 1.4, 3.9, 4.3, "Pillar 1: Reallocate Kit Budget",
        [
            "Action: Shift 20–25% of standalone Boundary LED and overpriced Jersey Back spend into Lead Arm Sleeve + Digital Branded Content bundles.",
            "Target Inventory: Challenger Contenders (SRH, RR, KKR) & high-growth Emerging Value franchises (PBKS, LSG).",
            "Expected Impact: Improves portfolio ROI from ~1.3x to >2.2x and trims Blended CPM below ₹75.",
        ],
        accent_color=C_EMERALD,
        title_size=13,
        body_size=11,
    )
    add_card(
        s9, 4.71, 1.4, 3.9, 4.3, "Pillar 2: Playoff Escalator Clauses",
        [
            "Action: Replace flat 100% upfront cash fees with an 80/20 base-plus-performance structure.",
            "Contract Mechanism: Base fee covers 14 guaranteed league games; +20% bonus triggers only upon Qualifier / Final berth.",
            "Expected Impact: Eliminates downside risk (seen in CSK 0.98x & MI 1.09x non-playoff seasons) while sharing upside.",
        ],
        accent_color=C_TEAL,
        title_size=13,
        body_size=11,
    )
    add_card(
        s9, 8.87, 1.4, 3.9, 4.3, "Pillar 3: Demand Digital Exclusivity",
        [
            "Action: Mandate player-access reels, OTT mid-roll co-branding, and category exclusivity clauses inside every jersey deal.",
            "Rationale: Bundled deals deliver +30% higher Purchase Intent Lift (11.3% vs 8.7%) and 80% lower CPE.",
            "Measurement: Track post-match Quality Index & Brand Lift against pre-agreed 1.75x fair-value hurdle.",
        ],
        accent_color=C_NAVY,
        title_size=13,
        body_size=11,
    )

    add_card(
        s9, 0.55, 5.9, 12.22, 1.05, "Immediate Negotiation Priorities (Next Renewal Cycle)",
        [
            "• Renegotiate or restructure <1.0x contracts (Etihad, TVS Eurogrip, DP World, Greenply, Astral Pipes) using Scenario_Calculator breakeven fee benchmarks (15–25% fee reset or mandatory digital add-on).",
        ],
        accent_color=C_AMBER,
        title_size=11.5,
        body_size=10.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 10: Commercial Strategy for IPL Rights Holders
    # -------------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header_and_footer(
        s10,
        "Commercial Recommendations | IPL Rights Holders",
        "Rights Holder Playbook: Package Physical Kits with OTT/Social IP to Defend Pricing & Expand Inventory Yield",
        10,
    )

    add_card(
        s10, 0.55, 1.4, 5.95, 2.55, "1. Monetize Underpriced Challenger Yield (SRH, RR, KKR)",
        [
            "• Franchises delivering 2.2x–3.0x EMV/Fee yield are leaving 15–20% pricing power on the table during renewals.",
            "• Use verified Nielsen-style Quality Index & Blended CPM scorecards (₹52–₹60 vs ₹133+ legacy peers) to justify step-up rate cards.",
        ],
        accent_color=C_TEAL,
        title_size=12.5,
        body_size=10.5,
    )
    add_card(
        s10, 6.83, 1.4, 5.95, 2.55, "2. Curb Boundary LED Clutter via Premium Rotation",
        [
            "• Reduce simultaneous perimeter clutter from 5+ brands to 2–3 high-contrast dynamic slots per over.",
            "• Higher visual clarity boosts Quality Index from 18 to ~30+, transforming Boundary LED from a 0.91x drag into a 1.4x+ sellable tier.",
        ],
        accent_color=C_AMBER,
        title_size=12.5,
        body_size=10.5,
    )
    add_card(
        s10, 0.55, 4.15, 5.95, 2.7, "3. Productize 'Kit + Digital IP' Bundles",
        [
            "• Never sell physical Jersey Back/Sleeve inventory standalone; attach 6–8 co-branded OTT/Social docu-series & matchday reel assets.",
            "• Raises average contract value by ₹3–5 Cr per sponsor while lifting sponsor ROI above 2.0x—driving multi-year retention.",
        ],
        accent_color=C_EMERALD,
        title_size=12.5,
        body_size=10.5,
    )
    add_card(
        s10, 6.83, 4.15, 5.95, 2.7, "4. 90-Day Commercial Governance Cadence",
        [
            "• Pre-Season (Day 1–30): Run Scenario_Calculator pricing bands & category white-space pitch decks (target FMCG, Consumer Tech, EV).",
            "• In-Season (Day 31–75): Weekly SQL/Python match-exposure telemetry tracking in Monday.com for live sponsor QBRs.",
            "• Post-Season (Day 76–90): Deliver Fan Brand Lift + EMV ROI wrap reports to lock early multi-year renewals.",
        ],
        accent_color=C_NAVY,
        title_size=12.5,
        body_size=10.5,
    )

    out_path = DELIVERABLES_DIR / "IPL_Sponsorship_Strategy_Deck.pptx"
    prs.save(out_path)
    print(f"Saved PowerPoint deck to {out_path}")


if __name__ == "__main__":
    main()
