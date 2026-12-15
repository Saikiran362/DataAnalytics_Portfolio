"""Build a formula-driven, consulting-grade Excel Valuation & Scenario Workbook:
deliverables/IPL_Sponsorship_Valuation_Model.xlsx
"""

from __future__ import annotations

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from src.config import (
    DATA_PROCESSED_DIR,
    DELIVERABLES_DIR,
    OTT_CPM_BENCHMARK_INR,
    ROI_FAIR_MIN,
    ROI_HIGH_BARGAIN_MIN,
    SOCIAL_CPE_BENCHMARK_INR,
    TV_30S_SPOT_BENCHMARK_INR,
)

# Styling tokens
NAVY = "0B1F3A"
DEEP_BLUE = "143A66"
TEAL = "008B8B"
LIGHT_BG = "F4F6F9"
INPUT_BG = "E8F1FA"
WHITE = "FFFFFF"
BORDER_GRAY = "CBD5E1"
GREEN_BG = "D1FAE5"
GREEN_FG = "065F46"
AMBER_BG = "FEF3C7"
AMBER_FG = "92400E"
RED_BG = "FEE2E2"
RED_FG = "991B1B"

THIN_SIDE = Side(style="thin", color=BORDER_GRAY)
MED_NAVY = Side(style="medium", color=NAVY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(top=THIN_SIDE, bottom=MED_NAVY, left=THIN_SIDE, right=THIN_SIDE)

FONT_TITLE = Font(name="Calibri", size=16, bold=True, color=WHITE)
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
FONT_SEC_HDR = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_TBL_HDR = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_DATA = Font(name="Calibri", size=10, color="1E293B")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="0F172A")
FONT_INPUT = Font(name="Calibri", size=10, bold=True, color="003399")
FONT_KPI_VAL = Font(name="Calibri", size=15, bold=True, color=NAVY)
FONT_KPI_LBL = Font(name="Calibri", size=9, bold=True, color="475569")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_DEEP_BLUE = PatternFill("solid", fgColor=DEEP_BLUE)
FILL_TEAL = PatternFill("solid", fgColor=TEAL)
FILL_ZEBRA = PatternFill("solid", fgColor=LIGHT_BG)
FILL_INPUT = PatternFill("solid", fgColor=INPUT_BG)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)

FMT_CR = '₹#,##0.00" Cr"'
FMT_INR = "₹#,##0"
FMT_MULT = '0.00"x"'
FMT_PCT = "0.0%"
FMT_DEC1 = "#,##0.0"
FMT_INT = "#,##0"


def add_banner(ws, title: str, subtitle: str, max_col: int) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c1.font = FONT_TITLE
    c2.font = FONT_SUBTITLE
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for col in range(1, max_col + 1):
        ws.cell(row=1, column=col).fill = FILL_NAVY
        ws.cell(row=2, column=col).fill = FILL_DEEP_BLUE
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 20
    ws.views.sheetView[0].showGridLines = True


def style_table_header(ws, row: int, headers: list[str], fill=FILL_DEEP_BLUE) -> None:
    ws.row_dimensions[row].height = 26
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col_idx, value=text)
        cell.font = FONT_TBL_HDR
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def apply_verdict_formatting(ws, cell_range: str) -> None:
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(
            operator="equal",
            formula=['"High-ROI Bargain"'],
            fill=PatternFill("solid", fgColor=GREEN_BG),
            font=Font(name="Calibri", size=10, bold=True, color=GREEN_FG),
        ),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(
            operator="equal",
            formula=['"Fair Market Value"'],
            fill=PatternFill("solid", fgColor=AMBER_BG),
            font=Font(name="Calibri", size=10, bold=True, color=AMBER_FG),
        ),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(
            operator="equal",
            formula=['"Overpriced / Under-Leveraged"'],
            fill=PatternFill("solid", fgColor=RED_BG),
            font=Font(name="Calibri", size=10, bold=True, color=RED_FG),
        ),
    )


def apply_roi_formatting(ws, cell_range: str) -> None:
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(
            operator="greaterThanOrEqual",
            formula=[str(ROI_HIGH_BARGAIN_MIN)],
            fill=PatternFill("solid", fgColor=GREEN_BG),
            font=Font(name="Calibri", size=10, bold=True, color=GREEN_FG),
        ),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(
            operator="between",
            formula=[str(ROI_FAIR_MIN), str(ROI_HIGH_BARGAIN_MIN - 0.001)],
            fill=PatternFill("solid", fgColor=AMBER_BG),
            font=Font(name="Calibri", size=10, bold=True, color=AMBER_FG),
        ),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(
            operator="lessThan",
            formula=[str(ROI_FAIR_MIN)],
            fill=PatternFill("solid", fgColor=RED_BG),
            font=Font(name="Calibri", size=10, bold=True, color=RED_FG),
        ),
    )


def set_col_widths(ws, widths: dict[int, float]) -> None:
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def build_methodology_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("Valuation_Methodology")
    add_banner(
        ws,
        "IPL SPONSORSHIP VALUATION — NIELSEN-STYLE METHODOLOGY & BENCHMARKS",
        "All model formulas across Sponsor_Scorecard & Scenario_Calculator reference the parameter table below.",
        5,
    )

    ws.cell(row=4, column=1, value="1. Valuation Rate Card & Threshold Parameters").font = FONT_SEC_HDR
    style_table_header(ws, 5, ["Parameter", "Model Value", "Unit", "Nielsen-Style Rationale", "Model Cell Ref"])
    params = [
        ("TV 30-Sec Spot Benchmark Rate", TV_30S_SPOT_BENCHMARK_INR / 1e7, "INR Cr / 30s", "Base 30s linear TV spot value at 35M reach (₹24.5L)", "B6"),
        ("TV Benchmark Reach", 35.0, "Million Viewers", "Baseline match TV reach for linear spot scaling", "B7"),
        ("OTT Stream CPM Benchmark", OTT_CPM_BENCHMARK_INR, "INR / 1,000 Impr.", "CTV / OTT live-sports premium CPM benchmark", "B8"),
        ("Social Earned CPE Benchmark", SOCIAL_CPE_BENCHMARK_INR, "INR / Engagement", "Earned social interaction equivalent value", "B9"),
        ("Target Fair ROI Multiple", 1.75, "x Multiple", "Commercial benchmark for fair sponsor fee pricing", "B10"),
        ("High-ROI Bargain Threshold", ROI_HIGH_BARGAIN_MIN, "x Multiple", "Deals >= 2.00x classified as High-ROI Bargains", "B11"),
        ("Fair Market Lower Bound", ROI_FAIR_MIN, "x Multiple", "Deals < 1.35x flagged as Overpriced / Under-Leveraged", "B12"),
    ]
    for offset, (p_name, val, unit, rationale, ref) in enumerate(params):
        r = 6 + offset
        ws.row_dimensions[r].height = 21
        c1 = ws.cell(row=r, column=1, value=p_name)
        c2 = ws.cell(row=r, column=2, value=val)
        c3 = ws.cell(row=r, column=3, value=unit)
        c4 = ws.cell(row=r, column=4, value=rationale)
        c5 = ws.cell(row=r, column=5, value=ref)
        for c in (c1, c2, c3, c4, c5):
            c.font = FONT_DATA
            c.border = CELL_BORDER
        c2.font = FONT_INPUT
        c2.fill = FILL_INPUT
        c2.alignment = Alignment(horizontal="right", vertical="center")
        if offset == 0:
            c2.number_format = "0.000"
        elif offset in (4, 5, 6):
            c2.number_format = FMT_MULT
        else:
            c2.number_format = "#,##0.0"

    ws.cell(row=15, column=1, value="2. Quality Index (QI) & Equivalent Media Value (EMV) Equations").font = FONT_SEC_HDR
    style_table_header(ws, 16, ["Metric", "Formula Specification", "Scale / Unit", "Analytical Purpose", "Notes"])
    eqs = [
        ("Quality Index (QI)", "100 * CLIP(Prominence * Clarity * ClutterDiscount * LiveMultiplier * LeverageFactor, 0.05, 1.00)", "0 - 100 Score", "Discounts raw screen time for clutter, replays & placement size", "ClutterDiscount = 1 / (1 + 0.12*(Clutter-1))"),
        ("Linear TV EMV", "(Raw TV Sec / 30) * (QI / 100) * TV_30s_Rate * (TV_Reach_M / 35)", "INR Crores", "Quantifies quality-adjusted broadcast value", "Scales directly with match audience reach"),
        ("OTT Digital EMV", "(OTT_Quality_Impr_M * OTT_CPM_INR) / 10,000", "INR Crores", "Values CTV/mobile streaming impressions", "1M impressions * ₹210 CPM = ₹0.021 Cr"),
        ("Social Earned EMV", "(Social_Engagements_k * Social_CPE_INR) / 10,000", "INR Crores", "Captures fan-amplified earned media value", "1k engagements * ₹18 CPE = ₹0.0018 Cr"),
        ("Sponsorship ROI Multiple", "Total EMV (INR Cr) / Annual Fee (INR Cr)", "x Multiple", "Core commercial return metric for sponsors", "Compares media value against cash rights fee"),
        ("Blended CPM", "(Annual Fee Cr * 10,000) / Total Quality Impressions (M)", "INR / 1,000 Impr.", "Cross-platform cost efficiency metric", "Lower CPM indicates superior reach efficiency"),
    ]
    for offset, row_vals in enumerate(eqs):
        r = 17 + offset
        ws.row_dimensions[r].height = 28
        for c_i, v in enumerate(row_vals, start=1):
            cell = ws.cell(row=r, column=c_i, value=v)
            cell.font = FONT_BOLD if c_i == 1 else FONT_DATA
            cell.border = CELL_BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)

    set_col_widths(ws, {1: 30, 2: 44, 3: 18, 4: 44, 5: 28})


def build_sponsor_scorecard_sheet(wb: Workbook, df: pd.DataFrame) -> int:
    ws = wb.create_sheet("Sponsor_Scorecard")
    add_banner(
        ws,
        "SPONSOR CONTRACT SCORECARD — FULL PORTFOLIO VALUATION (28 CONTRACTS)",
        "Yellow/Blue formula cells dynamically calculate EMV, Surplus, ROI Multiple, Blended CPM, CPE, Fair Fee, and Verdict.",
        23,
    )

    headers = [
        "Sponsor ID",          # A (1)
        "Brand",               # B (2)
        "Category",            # C (3)
        "Franchise",           # D (4)
        "Market Tier",         # E (5)
        "Playoffs",            # F (6)
        "Asset Tier",          # G (7)
        "Digital Bundle",      # H (8)
        "Matches",             # I (9)
        "Avg QI",              # J (10)
        "Quality Impr (M)",    # K (11)
        "Social Eng (k)",      # L (12)
        "Annual Fee (Cr)",     # M (13)
        "TV EMV (Cr)",         # N (14)
        "OTT EMV (Cr)",        # O (15)
        "Social EMV (Cr)",     # P (16)
        "Total EMV (Cr)",      # Q (17) -> =SUM(N:P)
        "Net Surplus (Cr)",    # R (18) -> =Q-M
        "ROI Multiple",        # S (19) -> =Q/M
        "Blended CPM (₹)",     # T (20) -> =(M*10000)/K
        "CPE (₹)",             # U (21) -> =(M*10000)/L
        "Fair Fee @1.75x",     # V (22) -> =Q/Valuation_Methodology!$B$10
        "Deal Verdict",        # W (23) -> =IF(S>=...)
    ]
    style_table_header(ws, 4, headers)

    start_row = 5
    for idx, r in df.iterrows():
        row_num = start_row + idx
        ws.row_dimensions[row_num].height = 20
        fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE

        vals = [
            r["sponsor_id"],
            r["brand_name"],
            r["category"],
            r["franchise_id"],
            r["market_tier"],
            "Yes" if int(r["made_playoffs"]) == 1 else "No",
            r["asset_name"],
            "Yes" if int(r["is_bundled_digital"]) == 1 else "No",
            int(r["matches_played"]),
            round(float(r["avg_quality_index"]), 2),
            round(float(r["total_quality_impressions_m"]), 2),
            round(float(r["social_engagements_k"]), 1),
            round(float(r["annual_fee_cr"]), 2),
            round(float(r["tv_emv_cr"]), 2),
            round(float(r["ott_emv_cr"]), 2),
            round(float(r["social_emv_cr"]), 2),
            f"=SUM(N{row_num}:P{row_num})",
            f"=Q{row_num}-M{row_num}",
            f"=Q{row_num}/M{row_num}",
            f"=(M{row_num}*10000)/K{row_num}",
            f"=(M{row_num}*10000)/L{row_num}",
            f"=Q{row_num}/Valuation_Methodology!$B$10",
            f'=IF(S{row_num}>=Valuation_Methodology!$B$11,"High-ROI Bargain",IF(S{row_num}>=Valuation_Methodology!$B$12,"Fair Market Value","Overpriced / Under-Leveraged"))',
        ]
        for col_idx, val in enumerate(vals, start=1):
            c = ws.cell(row=row_num, column=col_idx, value=val)
            c.font = FONT_BOLD if col_idx in (2, 17, 19) else FONT_DATA
            c.fill = fill
            c.border = CELL_BORDER
            if col_idx in (1, 4, 6, 8, 9):
                c.alignment = Alignment(horizontal="center", vertical="center")
            elif col_idx >= 10 and col_idx <= 22:
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

        ws.cell(row=row_num, column=10).number_format = FMT_DEC1
        ws.cell(row=row_num, column=11).number_format = FMT_DEC1
        ws.cell(row=row_num, column=12).number_format = FMT_INT
        for c_cr in (13, 14, 15, 16, 17, 18, 22):
            ws.cell(row=row_num, column=c_cr).number_format = FMT_CR
        ws.cell(row=row_num, column=19).number_format = FMT_MULT
        ws.cell(row=row_num, column=20).number_format = FMT_INR
        ws.cell(row=row_num, column=21).number_format = FMT_INR

    end_row = start_row + len(df) - 1
    tot_row = end_row + 1
    ws.row_dimensions[tot_row].height = 24
    ws.cell(row=tot_row, column=1, value="PORTFOLIO")
    ws.cell(row=tot_row, column=2, value="Total / Weighted Avg")
    ws.cell(row=tot_row, column=9, value=f"=AVERAGE(I{start_row}:I{end_row})")
    ws.cell(row=tot_row, column=10, value=f"=AVERAGE(J{start_row}:J{end_row})")
    ws.cell(row=tot_row, column=11, value=f"=SUM(K{start_row}:K{end_row})")
    ws.cell(row=tot_row, column=12, value=f"=SUM(L{start_row}:L{end_row})")
    for col_sum in (13, 14, 15, 16, 17, 18, 22):
        col_let = get_column_letter(col_sum)
        ws.cell(row=tot_row, column=col_sum, value=f"=SUM({col_let}{start_row}:{col_let}{end_row})")
    ws.cell(row=tot_row, column=19, value=f"=Q{tot_row}/M{tot_row}")
    ws.cell(row=tot_row, column=20, value=f"=(M{tot_row}*10000)/K{tot_row}")
    ws.cell(row=tot_row, column=21, value=f"=(M{tot_row}*10000)/L{tot_row}")
    ws.cell(row=tot_row, column=23, value=f'=COUNTIF(W{start_row}:W{end_row},"High-ROI Bargain")&" High-ROI Deals"')

    for col_idx in range(1, 24):
        c = ws.cell(row=tot_row, column=col_idx)
        c.font = FONT_BOLD
        c.fill = PatternFill("solid", fgColor="E2E8F0")
        c.border = TOTAL_BORDER
    ws.cell(row=tot_row, column=10).number_format = FMT_DEC1
    ws.cell(row=tot_row, column=11).number_format = FMT_DEC1
    ws.cell(row=tot_row, column=12).number_format = FMT_INT
    for c_cr in (13, 14, 15, 16, 17, 18, 22):
        ws.cell(row=tot_row, column=c_cr).number_format = FMT_CR
    ws.cell(row=tot_row, column=19).number_format = FMT_MULT
    ws.cell(row=tot_row, column=20).number_format = FMT_INR
    ws.cell(row=tot_row, column=21).number_format = FMT_INR

    # Also add survey columns in X..AA (hidden/reference or visible? Visible! Adds recall & intent lift for SUMIFS/AVERAGEIFS!)
    extra_headers = ["Aided Recall %", "Unaided Recall %", "Brand Fav Lift %", "Intent Lift %"]
    for offset, eh in enumerate(extra_headers):
        col_i = 24 + offset
        cell = ws.cell(row=4, column=col_i, value=eh)
        cell.font = FONT_TBL_HDR
        cell.fill = FILL_TEAL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER
        for idx, r in df.iterrows():
            rn = start_row + idx
            val_map = [
                float(r["aided_recall_pct"]) / 100.0,
                float(r["unaided_recall_pct"]) / 100.0,
                float(r["brand_favorability_lift_pct"]) / 100.0,
                float(r["purchase_intent_lift_pct"]) / 100.0,
            ]
            ec = ws.cell(row=rn, column=col_i, value=val_map[offset])
            ec.font = FONT_DATA
            ec.fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
            ec.border = CELL_BORDER
            ec.number_format = FMT_PCT
            ec.alignment = Alignment(horizontal="right", vertical="center")
        tc = ws.cell(row=tot_row, column=col_i, value=f"=AVERAGE({get_column_letter(col_i)}{start_row}:{get_column_letter(col_i)}{end_row})")
        tc.font = FONT_BOLD
        tc.fill = PatternFill("solid", fgColor="E2E8F0")
        tc.border = TOTAL_BORDER
        tc.number_format = FMT_PCT

    apply_roi_formatting(ws, f"S{start_row}:S{end_row}")
    apply_verdict_formatting(ws, f"W{start_row}:W{end_row}")
    ws.freeze_panes = "E5"
    set_col_widths(
        ws,
        {
            1: 11, 2: 18, 3: 22, 4: 10, 5: 19, 6: 9, 7: 28, 8: 13, 9: 9, 10: 9,
            11: 15, 12: 14, 13: 14, 14: 13, 15: 13, 16: 13, 17: 14, 18: 15, 19: 13,
            20: 15, 21: 11, 22: 15, 23: 26, 24: 13, 25: 14, 26: 14, 27: 13,
        },
    )
    return end_row


def build_asset_tier_sheet(wb: Workbook, asset_df: pd.DataFrame, scorecard_end: int) -> None:
    ws = wb.create_sheet("Asset_Tier_Benchmarks")
    add_banner(
        ws,
        "ASSET TIER BENCHMARKS — INVENTORY ECONOMICS & PRICING GUIDANCE",
        "All metrics dynamically aggregate from Sponsor_Scorecard using COUNTIF, SUMIF, and AVERAGEIF formulas.",
        11,
    )

    headers = [
        "Asset Tier",
        "Asset Group",
        "Contracts",
        "Avg Fee (Cr)",
        "Avg Total EMV (Cr)",
        "Avg Quality Index",
        "Avg ROI Multiple",
        "Avg Blended CPM (₹)",
        "Avg CPE (₹)",
        "Avg Aided Recall %",
        "Avg Intent Lift %",
    ]
    style_table_header(ws, 4, headers)

    sc_g = f"Sponsor_Scorecard!$G$5:$G${scorecard_end}"
    ordered_assets = asset_df.sort_values("avg_roi_multiple", ascending=False).reset_index(drop=True)
    for idx, r in ordered_assets.iterrows():
        rn = 5 + idx
        ws.row_dimensions[rn].height = 22
        fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        vals = [
            r["asset_name"],
            r["asset_group"],
            f'=COUNTIF({sc_g},A{rn})',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$M$5:$M${scorecard_end})',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$Q$5:$Q${scorecard_end})',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$J$5:$J${scorecard_end})',
            f'=E{rn}/D{rn}',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$T$5:$T${scorecard_end})',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$U$5:$U${scorecard_end})',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$X$5:$X${scorecard_end})',
            f'=AVERAGEIF({sc_g},A{rn},Sponsor_Scorecard!$AA$5:$AA${scorecard_end})',
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws.cell(row=rn, column=ci, value=val)
            c.font = FONT_BOLD if ci in (1, 7) else FONT_DATA
            c.fill = fill
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="left" if ci <= 2 else ("center" if ci == 3 else "right"), vertical="center")
        ws.cell(row=rn, column=4).number_format = FMT_CR
        ws.cell(row=rn, column=5).number_format = FMT_CR
        ws.cell(row=rn, column=6).number_format = FMT_DEC1
        ws.cell(row=rn, column=7).number_format = FMT_MULT
        ws.cell(row=rn, column=8).number_format = FMT_INR
        ws.cell(row=rn, column=9).number_format = FMT_INR
        ws.cell(row=rn, column=10).number_format = FMT_PCT
        ws.cell(row=rn, column=11).number_format = FMT_PCT

    apply_roi_formatting(ws, "G5:G10")

    # Embedded Bar Chart: Avg Fee vs Avg Total EMV
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Average Sponsorship Fee vs. Delivered EMV by Asset Tier (INR Cr)"
    chart.y_axis.title = "INR Crores"
    data_ref = Reference(ws, min_col=4, max_col=5, min_row=4, max_row=10)
    cats_ref = Reference(ws, min_col=1, min_row=5, max_row=10)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 20
    chart.height = 11
    ws.add_chart(chart, "A13")

    set_col_widths(ws, {1: 31, 2: 15, 3: 11, 4: 14, 5: 17, 6: 16, 7: 16, 8: 18, 9: 13, 10: 17, 11: 16})


def build_franchise_sheet(wb: Workbook, fran_df: pd.DataFrame, scorecard_end: int) -> None:
    ws = wb.create_sheet("Franchise_Valuation")
    add_banner(
        ws,
        "FRANCHISE COMMERCIAL YIELD — RIGHTS HOLDER VALUATION SCORECARD",
        "Evaluates sponsorship inventory yield, cross-platform CPM, playoff uplift, and fan brand lift across all 10 franchises.",
        12,
    )

    headers = [
        "Franchise ID",
        "Franchise Name",
        "Market Tier",
        "Playoffs",
        "Active Deals",
        "Total Fee Rev (Cr)",
        "Total EMV Delivered (Cr)",
        "EMV / Fee Yield",
        "Avg Blended CPM (₹)",
        "Avg Aided Recall %",
        "Avg Intent Lift %",
        "Playoff Uplift %",
    ]
    style_table_header(ws, 4, headers)

    sc_d = f"Sponsor_Scorecard!$D$5:$D${scorecard_end}"
    for idx, r in fran_df.iterrows():
        rn = 5 + idx
        ws.row_dimensions[rn].height = 22
        fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        po_uplift = float(r["playoff_emv_uplift_pct"]) / 100.0 if pd.notna(r["playoff_emv_uplift_pct"]) else 0.0
        vals = [
            r["franchise_id"],
            r["franchise_name"],
            r["market_tier"],
            "Yes" if int(r["made_playoffs"]) == 1 else "No",
            f"=COUNTIF({sc_d},A{rn})",
            f"=SUMIF({sc_d},A{rn},Sponsor_Scorecard!$M$5:$M${scorecard_end})",
            f"=SUMIF({sc_d},A{rn},Sponsor_Scorecard!$Q$5:$Q${scorecard_end})",
            f"=G{rn}/F{rn}",
            f"=AVERAGEIF({sc_d},A{rn},Sponsor_Scorecard!$T$5:$T${scorecard_end})",
            f"=AVERAGEIF({sc_d},A{rn},Sponsor_Scorecard!$X$5:$X${scorecard_end})",
            f"=AVERAGEIF({sc_d},A{rn},Sponsor_Scorecard!$AA$5:$AA${scorecard_end})",
            po_uplift,
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws.cell(row=rn, column=ci, value=val)
            c.font = FONT_BOLD if ci in (1, 8) else FONT_DATA
            c.fill = fill
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="center" if ci in (1, 4, 5) else ("left" if ci <= 3 else "right"), vertical="center")
        ws.cell(row=rn, column=6).number_format = FMT_CR
        ws.cell(row=rn, column=7).number_format = FMT_CR
        ws.cell(row=rn, column=8).number_format = FMT_MULT
        ws.cell(row=rn, column=9).number_format = FMT_INR
        ws.cell(row=rn, column=10).number_format = FMT_PCT
        ws.cell(row=rn, column=11).number_format = FMT_PCT
        ws.cell(row=rn, column=12).number_format = FMT_PCT

    apply_roi_formatting(ws, "H5:H14")

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Franchise Sponsorship Revenue vs. Delivered Media Value (INR Cr)"
    chart.y_axis.title = "INR Crores"
    chart.add_data(Reference(ws, min_col=6, max_col=7, min_row=4, max_row=14), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=5, max_row=14))
    chart.width = 21
    chart.height = 11
    ws.add_chart(chart, "A17")

    set_col_widths(ws, {1: 12, 2: 26, 3: 20, 4: 10, 5: 12, 6: 18, 7: 21, 8: 15, 9: 18, 10: 17, 11: 16, 12: 16})


def build_scenario_sheet(wb: Workbook, scorecard_end: int) -> None:
    ws = wb.create_sheet("Scenario_Calculator")
    add_banner(
        ws,
        "INTERACTIVE WHAT-IF SCENARIO & FEE SENSITIVITY SIMULATOR",
        "Select any Sponsor ID in C5 and adjust blue input assumptions (C10:C13) to model negotiation discounts, playoff upside & digital bundling.",
        9,
    )

    # Left panel: Contract Selection & Baseline Lookup
    ws.cell(row=4, column=1, value="1. Contract Selection & Baseline Profile").font = FONT_SEC_HDR
    style_table_header(ws, 5, ["Input / Baseline Field", "Formula / Value", "Notes"], fill=FILL_TEAL)

    sc_ids = f"Sponsor_Scorecard!$A$5:$A${scorecard_end}"
    dv = DataValidation(type="list", formula1=f"={sc_ids}", allow_blank=False)
    ws.add_data_validation(dv)

    # Wait: let's put Contract selector in B6 so columns A, B, C are clean!
    baseline_rows = [
        ("Select Sponsor ID", "SP05", "Use dropdown to switch contract (e.g. SP01..SP28)", True, None),
        ("Brand & Franchise", f'=INDEX(Sponsor_Scorecard!$B$5:$B${scorecard_end},MATCH(B6,{sc_ids},0))&" ("&INDEX(Sponsor_Scorecard!$D$5:$D${scorecard_end},MATCH(B6,{sc_ids},0))&")"', "Auto-pulled via INDEX/MATCH", False, None),
        ("Asset Tier", f"=INDEX(Sponsor_Scorecard!$G$5:$G${scorecard_end},MATCH(B6,{sc_ids},0))", "Contracted placement tier", False, None),
        ("Baseline Annual Fee (Cr)", f"=INDEX(Sponsor_Scorecard!$M$5:$M${scorecard_end},MATCH(B6,{sc_ids},0))", "Current cash rights fee", False, FMT_CR),
        ("Baseline TV EMV (Cr)", f"=INDEX(Sponsor_Scorecard!$N$5:$N${scorecard_end},MATCH(B6,{sc_ids},0))", "Linear TV value", False, FMT_CR),
        ("Baseline OTT EMV (Cr)", f"=INDEX(Sponsor_Scorecard!$O$5:$O${scorecard_end},MATCH(B6,{sc_ids},0))", "Streaming digital value", False, FMT_CR),
        ("Baseline Social EMV (Cr)", f"=INDEX(Sponsor_Scorecard!$P$5:$P${scorecard_end},MATCH(B6,{sc_ids},0))", "Earned social media value", False, FMT_CR),
        ("Baseline Total EMV (Cr)", "=SUM(B10:B12)", "Baseline cross-platform EMV", False, FMT_CR),
        ("Baseline Quality Impr (M)", f"=INDEX(Sponsor_Scorecard!$K$5:$K${scorecard_end},MATCH(B6,{sc_ids},0))", "Cross-platform quality impressions", False, FMT_DEC1),
        ("Baseline ROI Multiple", "=B13/B9", "Current EMV / Fee", False, FMT_MULT),
    ]
    for idx, (lbl, val, note, is_inp, num_fmt) in enumerate(baseline_rows):
        rn = 6 + idx
        ws.row_dimensions[rn].height = 21
        c1 = ws.cell(row=rn, column=1, value=lbl)
        c2 = ws.cell(row=rn, column=2, value=val)
        c3 = ws.cell(row=rn, column=3, value=note)
        for c in (c1, c2, c3):
            c.font = FONT_DATA
            c.border = CELL_BORDER
        if is_inp:
            c2.font = FONT_INPUT
            c2.fill = FILL_INPUT
            c2.alignment = Alignment(horizontal="center", vertical="center")
            dv.add(c2)
        elif num_fmt:
            c2.font = FONT_BOLD
            c2.number_format = num_fmt
            c2.alignment = Alignment(horizontal="right", vertical="center")

    # Scenario Levers (Rows 17..22)
    ws.cell(row=17, column=1, value="2. Editable Scenario Levers (What-If Drivers)").font = FONT_SEC_HDR
    style_table_header(ws, 18, ["Scenario Lever", "Input Value", "Commercial Meaning"], fill=FILL_DEEP_BLUE)
    levers = [
        ("Fee Negotiation Adjustment %", -0.10, "-10% = Negotiate 10% fee discount; +10% = rights fee hike", FMT_PCT),
        ("Playoff Qualification Uplift %", 0.25, "+25% incremental exposure if franchise reaches playoffs", FMT_PCT),
        ("OTT & Digital Viewership Growth %", 0.18, "Projected YoY OTT streaming reach growth", FMT_PCT),
        ("Digital Content Bundle Boost %", 0.35, "Uplift on OTT + Social EMV from bundling digital IP rights", FMT_PCT),
        ("Target ROI Multiple Benchmark", 2.00, "Target commercial hurdle rate for renewal", FMT_MULT),
    ]
    for idx, (lbl, val, note, nfmt) in enumerate(levers):
        rn = 19 + idx
        ws.row_dimensions[rn].height = 21
        c1 = ws.cell(row=rn, column=1, value=lbl)
        c2 = ws.cell(row=rn, column=2, value=val)
        c3 = ws.cell(row=rn, column=3, value=note)
        for c in (c1, c2, c3):
            c.font = FONT_DATA
            c.border = CELL_BORDER
        c2.font = FONT_INPUT
        c2.fill = FILL_INPUT
        c2.number_format = nfmt
        c2.alignment = Alignment(horizontal="right", vertical="center")

    # Right Panel (Cols E..G): Simulated Commercial Outcomes
    ws.cell(row=4, column=5, value="3. Simulated Commercial Outcomes").font = FONT_SEC_HDR
    style_table_header(ws, 5, ["", "", "", "", "Simulated Output KPI", "Projected Value", "Delta vs. Baseline"], fill=FILL_NAVY)
    # Remove header text from A..D in row 5? Wait: style_table_header wrote A5:G5! Let's only style E5:G5!
    # Fix row 5 columns 1..3 back to our first table header!
    style_table_header(ws, 5, ["Input / Baseline Field", "Formula / Value", "Notes"], fill=FILL_TEAL)
    ws.cell(row=5, column=4, value=None).fill = PatternFill(fill_type=None)
    ws.cell(row=5, column=4).border = Border()
    for col_i, txt in zip((5, 6, 7), ("Simulated Output KPI", "Projected Value", "Delta vs. Baseline")):
        c = ws.cell(row=5, column=col_i, value=txt)
        c.font = FONT_TBL_HDR
        c.fill = FILL_NAVY
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = CELL_BORDER

    sim_rows = [
        ("Simulated Annual Fee (Cr)", "=B9*(1+B19)", "=F6-B9", FMT_CR, FMT_CR),
        ("Simulated TV EMV (Cr)", "=B10*(1+B20)", "=F7-B10", FMT_CR, FMT_CR),
        ("Simulated OTT EMV (Cr)", "=B11*(1+B20)*(1+B21)*(1+B22)", "=F8-B11", FMT_CR, FMT_CR),
        ("Simulated Social EMV (Cr)", "=B12*(1+B20)*(1+B22)", "=F9-B12", FMT_CR, FMT_CR),
        ("Simulated Total EMV (Cr)", "=SUM(F7:F9)", "=F10-B13", FMT_CR, FMT_CR),
        ("Simulated Net Value Surplus (Cr)", "=F10-F6", "=F11-(B13-B9)", FMT_CR, FMT_CR),
        ("Simulated ROI Multiple", "=F10/F6", "=F12-B15", FMT_MULT, '+0.00"x";-0.00"x";0.00"x"'),
        ("Simulated Blended CPM (₹)", "=(F6*10000)/(B14*(1+B20)*(1+B21*0.4))", "=F13-((B9*10000)/B14)", FMT_INR, '+₹#,##0;-₹#,##0;₹0'),
        ("Max Fair Fee @ Target ROI", "=F10/B23", "=F14-F6", FMT_CR, FMT_CR),
        ("Simulated Deal Verdict", '=IF(F12>=Valuation_Methodology!$B$11,"High-ROI Bargain",IF(F12>=Valuation_Methodology!$B$12,"Fair Market Value","Overpriced / Under-Leveraged"))', "-", None, None),
    ]
    for idx, (lbl, f_val, f_delta, fmt1, fmt2) in enumerate(sim_rows):
        rn = 6 + idx
        c5 = ws.cell(row=rn, column=5, value=lbl)
        c6 = ws.cell(row=rn, column=6, value=f_val)
        c7 = ws.cell(row=rn, column=7, value=f_delta)
        for c in (c5, c6, c7):
            c.font = FONT_BOLD if idx in (4, 6, 9) else FONT_DATA
            c.border = CELL_BORDER
            c.fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        if fmt1:
            c6.number_format = fmt1
            c6.alignment = Alignment(horizontal="right", vertical="center")
        else:
            c6.alignment = Alignment(horizontal="center", vertical="center")
        if fmt2:
            c7.number_format = fmt2
            c7.alignment = Alignment(horizontal="right", vertical="center")
        else:
            c7.alignment = Alignment(horizontal="center", vertical="center")

    apply_roi_formatting(ws, "F12:F12")
    apply_verdict_formatting(ws, "F15:F15")

    # 2-Way Sensitivity Table (Rows 18..25, Cols E..J): ROI Multiple across Fee Change % vs Exposure Uplift %
    ws.cell(row=17, column=5, value="4. 2-Way ROI Sensitivity: Fee Adjustment % (Cols) vs. Playoff/Digital Uplift % (Rows)").font = FONT_SEC_HDR
    fee_steps = [-0.20, -0.10, 0.00, 0.10, 0.20]
    exp_steps = [0.00, 0.10, 0.20, 0.30, 0.40]

    corner = ws.cell(row=18, column=5, value="Uplift \\ Fee Δ")
    corner.font = FONT_TBL_HDR
    corner.fill = FILL_NAVY
    corner.alignment = Alignment(horizontal="center", vertical="center")
    corner.border = CELL_BORDER
    for j, f_adj in enumerate(fee_steps):
        hc = ws.cell(row=18, column=6 + j, value=f_adj)
        hc.font = FONT_TBL_HDR
        hc.fill = FILL_DEEP_BLUE
        hc.number_format = "+0%;-0%;0%"
        hc.alignment = Alignment(horizontal="center", vertical="center")
        hc.border = CELL_BORDER

    for i, e_adj in enumerate(exp_steps):
        rn = 19 + i
        rc = ws.cell(row=rn, column=5, value=e_adj)
        rc.font = FONT_TBL_HDR
        rc.fill = FILL_TEAL
        rc.number_format = "+0%;-0%;0%"
        rc.alignment = Alignment(horizontal="center", vertical="center")
        rc.border = CELL_BORDER
        for j in range(len(fee_steps)):
            col_let = get_column_letter(6 + j)
            cell = ws.cell(row=rn, column=6 + j, value=f"=($B$13*(1+$E{rn}))/($B$9*(1+{col_let}$18))")
            cell.font = FONT_BOLD
            cell.number_format = FMT_MULT
            cell.alignment = Alignment(horizontal="right", vertical="center")
            cell.border = CELL_BORDER

    apply_roi_formatting(ws, "F19:J23")
    set_col_widths(ws, {1: 30, 2: 26, 3: 44, 4: 4, 5: 30, 6: 16, 7: 16, 8: 12, 9: 12, 10: 12})


def build_executive_summary_sheet(wb: Workbook, asset_df: pd.DataFrame, scorecard_end: int) -> None:
    ws = wb.create_sheet("Executive_Summary", 0)
    add_banner(
        ws,
        "IPL SPONSORSHIP VALUE ANALYSIS — NIELSEN SPORTS EXECUTIVE SUMMARY",
        "Cross-Platform Commercial Valuation Model (TV Broadcast + OTT Streaming + Earned Social + Fan Brand Lift) | 10 Franchises | 74 Matches",
        10,
    )

    # Row 4-6: KPI Cards (6 cards across columns)
    ws.cell(row=4, column=1, value="PORTFOLIO HEADLINE KPIs (LIVE FORMULA ROLLUP)").font = FONT_SEC_HDR
    kpis = [
        (1, "TOTAL SPONSOR SPEND", f"=SUM(Sponsor_Scorecard!M5:M{scorecard_end})", FMT_CR),
        (3, "TOTAL DELIVERED EMV", f"=SUM(Sponsor_Scorecard!Q5:Q{scorecard_end})", FMT_CR),
        (5, "PORTFOLIO ROI MULTIPLE", f"=SUM(Sponsor_Scorecard!Q5:Q{scorecard_end})/SUM(Sponsor_Scorecard!M5:M{scorecard_end})", FMT_MULT),
        (7, "WEIGHTED BLENDED CPM", f"=(SUM(Sponsor_Scorecard!M5:M{scorecard_end})*10000)/SUM(Sponsor_Scorecard!K5:K{scorecard_end})", FMT_INR),
        (9, "HIGH-ROI BARGAINS (>=2.0x)", f'=COUNTIF(Sponsor_Scorecard!W5:W{scorecard_end},"High-ROI Bargain")', FMT_INT),
    ]
    ws.row_dimensions[5].height = 18
    ws.row_dimensions[6].height = 28
    for start_c, title, formula, nfmt in kpis:
        ws.merge_cells(start_row=5, start_column=start_c, end_row=5, end_column=start_c + 1)
        ws.merge_cells(start_row=6, start_column=start_c, end_row=6, end_column=start_c + 1)
        lbl_c = ws.cell(row=5, column=start_c, value=title)
        val_c = ws.cell(row=6, column=start_c, value=formula)
        lbl_c.font = FONT_KPI_LBL
        val_c.font = FONT_KPI_VAL
        lbl_c.alignment = Alignment(horizontal="center", vertical="center")
        val_c.alignment = Alignment(horizontal="center", vertical="center")
        val_c.number_format = nfmt
        for r_i in (5, 6):
            for c_i in (start_c, start_c + 1):
                cell = ws.cell(row=r_i, column=c_i)
                cell.fill = PatternFill("solid", fgColor=LIGHT_BG)
                cell.border = CELL_BORDER

    # Deal Verdict Breakdown Table (Rows 8..12, Cols 1..5)
    ws.cell(row=8, column=1, value="DEAL VALUATION TIER BREAKDOWN").font = FONT_SEC_HDR
    style_table_header(ws, 9, ["Deal Verdict", "Contracts", "Total Spend (Cr)", "Total EMV (Cr)", "Avg ROI Multiple"], fill=FILL_DEEP_BLUE)
    verdicts = ["High-ROI Bargain", "Fair Market Value", "Overpriced / Under-Leveraged"]
    sc_w = f"Sponsor_Scorecard!$W$5:$W${scorecard_end}"
    for idx, v in enumerate(verdicts):
        rn = 10 + idx
        ws.row_dimensions[rn].height = 21
        vals = [
            v,
            f"=COUNTIF({sc_w},A{rn})",
            f"=SUMIF({sc_w},A{rn},Sponsor_Scorecard!$M$5:$M${scorecard_end})",
            f"=SUMIF({sc_w},A{rn},Sponsor_Scorecard!$Q$5:$Q${scorecard_end})",
            f"=D{rn}/C{rn}",
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws.cell(row=rn, column=ci, value=val)
            c.font = FONT_BOLD if ci in (1, 5) else FONT_DATA
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="left" if ci == 1 else ("center" if ci == 2 else "right"), vertical="center")
        ws.cell(row=rn, column=3).number_format = FMT_CR
        ws.cell(row=rn, column=4).number_format = FMT_CR
        ws.cell(row=rn, column=5).number_format = FMT_MULT
    apply_verdict_formatting(ws, "A10:A12")
    apply_roi_formatting(ws, "E10:E12")

    # Digital Bundling Comparison Table (Rows 8..11, Cols 7..10)
    ws.cell(row=8, column=7, value="DIGITAL BUNDLING IMPACT").font = FONT_SEC_HDR
    for col_i, txt in zip((7, 8, 9, 10), ("Bundle Status", "Contracts", "Avg ROI", "Avg Intent Lift")):
        c = ws.cell(row=9, column=col_i, value=txt)
        c.font = FONT_TBL_HDR
        c.fill = FILL_TEAL
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = CELL_BORDER

    sc_h = f"Sponsor_Scorecard!$H$5:$H${scorecard_end}"
    for idx, (label, flag) in enumerate([("Bundled w/ Digital Add-On", "Yes"), ("Unbundled Physical Only", "No")]):
        rn = 10 + idx
        vals = [
            label,
            f'=COUNTIF({sc_h},"{flag}")',
            f'=AVERAGEIF({sc_h},"{flag}",Sponsor_Scorecard!$S$5:$S${scorecard_end})',
            f'=AVERAGEIF({sc_h},"{flag}",Sponsor_Scorecard!$AA$5:$AA${scorecard_end})',
        ]
        for ci, val in zip((7, 8, 9, 10), vals):
            c = ws.cell(row=rn, column=ci, value=val)
            c.font = FONT_BOLD if ci in (7, 9) else FONT_DATA
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="left" if ci == 7 else ("center" if ci == 8 else "right"), vertical="center")
        ws.cell(row=rn, column=9).number_format = FMT_MULT
        ws.cell(row=rn, column=10).number_format = FMT_PCT

    # Asset Tier Snapshot (Rows 14..21)
    ws.cell(row=14, column=1, value="ASSET TIER ROI & CPM SNAPSHOT (FROM ASSET_TIER_BENCHMARKS)").font = FONT_SEC_HDR
    style_table_header(
        ws,
        15,
        ["Asset Tier", "Contracts", "Avg Fee (Cr)", "Avg EMV (Cr)", "Avg ROI", "Blended CPM (₹)", "Avg QI", "Avg Recall %", "Avg Intent Lift %", "Strategic Role"],
        fill=FILL_NAVY,
    )
    roles = {
        "Digital & Social Branded Content": "Highest efficiency; pair with jersey rights",
        "Lead Arm / Sleeve": "Best on-kit value tier for challenger brands",
        "Helmet / Cap Front": "Low entry cost; close-up batter visibility",
        "Jersey Back (Lead)": "Balanced mid-funnel reach & visibility",
        "Boundary LED Perimeter": "High clutter discount; avoid standalone",
        "Jersey Front (Principal)": "Max scale; negotiate playoff & digital clauses",
    }
    ordered_assets = asset_df.sort_values("avg_roi_multiple", ascending=False).reset_index(drop=True)
    for idx, r in ordered_assets.iterrows():
        rn = 16 + idx
        at_row = 5 + idx
        ws.row_dimensions[rn].height = 21
        fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        vals = [
            f"=Asset_Tier_Benchmarks!A{at_row}",
            f"=Asset_Tier_Benchmarks!C{at_row}",
            f"=Asset_Tier_Benchmarks!D{at_row}",
            f"=Asset_Tier_Benchmarks!E{at_row}",
            f"=Asset_Tier_Benchmarks!G{at_row}",
            f"=Asset_Tier_Benchmarks!H{at_row}",
            f"=Asset_Tier_Benchmarks!F{at_row}",
            f"=Asset_Tier_Benchmarks!J{at_row}",
            f"=Asset_Tier_Benchmarks!K{at_row}",
            roles.get(r["asset_name"], ""),
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws.cell(row=rn, column=ci, value=val)
            c.font = FONT_BOLD if ci in (1, 5) else FONT_DATA
            c.fill = fill
            c.border = CELL_BORDER
            c.alignment = Alignment(horizontal="left" if ci in (1, 10) else ("center" if ci == 2 else "right"), vertical="center")
        ws.cell(row=rn, column=3).number_format = FMT_CR
        ws.cell(row=rn, column=4).number_format = FMT_CR
        ws.cell(row=rn, column=5).number_format = FMT_MULT
        ws.cell(row=rn, column=6).number_format = FMT_INR
        ws.cell(row=rn, column=7).number_format = FMT_DEC1
        ws.cell(row=rn, column=8).number_format = FMT_PCT
        ws.cell(row=rn, column=9).number_format = FMT_PCT

    apply_roi_formatting(ws, "E16:E21")

    # Embedded Chart: Average ROI Multiple by Asset Tier
    chart = BarChart()
    chart.type = "bar"
    chart.style = 10
    chart.title = "Average Sponsorship ROI Multiple by Asset Tier"
    chart.x_axis.title = "EMV / Fee Multiple"
    chart.add_data(Reference(ws, min_col=5, min_row=15, max_row=21), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=16, max_row=21))
    chart.legend = None
    chart.width = 19
    chart.height = 10
    ws.add_chart(chart, "A23")

    # Consulting Recommendations Box beside chart (Cols G..J, rows 23..35)
    ws.cell(row=23, column=7, value="COMMERCIAL STRATEGY RECOMMENDATIONS").font = FONT_SEC_HDR
    recs = [
        ("For Brand Sponsors:", "Reallocate 20-25% of standalone Jersey Front / LED budgets into Lead Arm + Digital Branded Content bundles on Challenger Playoff contenders."),
        ("For Negotiators:", "Use Playoff Escalator Clauses (base fee for 14 league games + performance bonus for Qualifier/Final appearances) instead of flat upfront premiums."),
        ("For Rights Holders:", "Bundle physical kit inventory with co-branded OTT/Social IP to justify 15-20% higher renewal yields without diluting on-jersey clutter."),
        ("Category Strategy:", "Avoid crowded categories (Fantasy/Fintech) without digital exclusivity—clutter depresses aided recall vs. under-penetrated categories."),
    ]
    for idx, (head, body) in enumerate(recs):
        rn = 24 + idx * 2
        ws.merge_cells(start_row=rn, start_column=7, end_row=rn + 1, end_column=10)
        c = ws.cell(row=rn, column=7, value=f"{head} {body}")
        c.font = FONT_DATA
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        for rr in (rn, rn + 1):
            for cc in range(7, 11):
                ws.cell(row=rr, column=cc).fill = PatternFill("solid", fgColor=LIGHT_BG)
                ws.cell(row=rr, column=cc).border = CELL_BORDER
        ws.row_dimensions[rn].height = 22
        ws.row_dimensions[rn + 1].height = 22

    set_col_widths(ws, {1: 30, 2: 11, 3: 15, 4: 15, 5: 13, 6: 16, 7: 26, 8: 12, 9: 14, 10: 36})


def main() -> None:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    sponsor_df = pd.read_csv(DATA_PROCESSED_DIR / "sponsor_valuation_summary.csv")
    asset_df = pd.read_csv(DATA_PROCESSED_DIR / "asset_tier_summary.csv")
    franchise_df = pd.read_csv(DATA_PROCESSED_DIR / "franchise_valuation_summary.csv")

    wb = Workbook()
    # remove default empty sheet after building ours
    default_ws = wb.active

    build_methodology_sheet(wb)
    scorecard_end = build_sponsor_scorecard_sheet(wb, sponsor_df)
    build_asset_tier_sheet(wb, asset_df, scorecard_end)
    build_franchise_sheet(wb, franchise_df, scorecard_end)
    build_scenario_sheet(wb, scorecard_end)
    build_executive_summary_sheet(wb, asset_df, scorecard_end)

    wb.remove(default_ws)

    # Set clean tab order: Executive_Summary, Scenario_Calculator, Sponsor_Scorecard, Asset_Tier_Benchmarks, Franchise_Valuation, Valuation_Methodology
    desired_order = [
        "Executive_Summary",
        "Scenario_Calculator",
        "Sponsor_Scorecard",
        "Asset_Tier_Benchmarks",
        "Franchise_Valuation",
        "Valuation_Methodology",
    ]
    wb._sheets = [wb[name] for name in desired_order]

    out_path = DELIVERABLES_DIR / "IPL_Sponsorship_Valuation_Model.xlsx"
    wb.save(out_path)
    print(f"Saved Excel workbook to {out_path}")


if __name__ == "__main__":
    main()
