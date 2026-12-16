"""Build a formula-driven 5-tab Excel workbook for PulseFlow SaaS Growth & A/B ROI.

Generates deliverables/PulseFlow_SaaS_Growth_and_AB_Model.xlsx with live Excel formulas,
blue input cells, a 2-way sensitivity matrix for Desktop A/B rollout ARR impact,
cohort retention formatting, and channel LTV:CAC unit economics.
"""

from __future__ import annotations

import json
from pathlib import Path

import openpyxl
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from src.config import DATA_PROCESSED_DIR, DELIVERABLES_DIR


def _styles() -> dict:
    thin = Side(style="thin", color="CBD5E1")
    med_navy = Side(style="medium", color="0F172A")
    return {
        "navy_fill": PatternFill("solid", fgColor="0F172A"),
        "sub_fill": PatternFill("solid", fgColor="1E3A8A"),
        "slate_fill": PatternFill("solid", fgColor="F1F5F9"),
        "input_fill": PatternFill("solid", fgColor="DBEAFE"),
        "accent_fill": PatternFill("solid", fgColor="ECFDF5"),
        "warn_fill": PatternFill("solid", fgColor="FFF1F2"),
        "title_font": Font(name="Calibri", size=14, bold=True, color="FFFFFF"),
        "sec_font": Font(name="Calibri", size=11, bold=True, color="0F172A"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "body_font": Font(name="Calibri", size=10, color="0F172A"),
        "bold_font": Font(name="Calibri", size=10, bold=True, color="0F172A"),
        "input_font": Font(name="Calibri", size=10, bold=True, color="1D4ED8"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "top_bottom": Border(top=med_navy, bottom=med_navy),
    }


def _auto_fit(ws, min_w: int = 12, max_w: int = 38) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            if cell.value is not None and not str(cell.value).startswith("="):
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(min_w, min(max_w, max_len + 4))


def build_excel_workbook() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        summary = json.load(f)

    wb = openpyxl.Workbook()
    st = _styles()

    # ==================================================================
    # TAB 1: Executive_Summary
    # ==================================================================
    ws_exec = wb.active
    ws_exec.title = "Executive_Summary"
    ws_exec.views.sheetView[0].showGridLines = True

    ws_exec.merge_cells("A1:G1")
    ws_exec["A1"] = "PulseFlow SaaS — Product Funnel, Cohort Retention & A/B Experiment Readout"
    ws_exec["A1"].font = st["title_font"]
    ws_exec["A1"].fill = st["navy_fill"]
    ws_exec["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_exec.row_dimensions[1].height = 30

    ws_exec["A3"] = "1. Portfolio & Growth KPIs (Formula-Linked to Marts)"
    ws_exec["A3"].font = st["sec_font"]

    kpi_headers = ["Metric", "Value", "Source / Interpretation"]
    for c_i, h in enumerate(kpi_headers, 1):
        cell = ws_exec.cell(4, c_i, h)
        cell.font = st["hdr_font"]
        cell.fill = st["sub_fill"]
        cell.border = st["border"]

    kpi_rows = [
        ("Clean Signups (Jan–Jun 2025)", "=PLG_Funnel_&_Aha!B5", "18,095 raw signups cleaned of 780 bots & 115 duplicates", "#,##0"),
        ("Activated Users (First Key Action)", "=PLG_Funnel_&_Aha!B7", "Primary funnel bottleneck (Step conversion < 50%)", "#,##0"),
        ("Paid Customers Converted", "=SUM(Channel_Unit_Economics!C5:C9)", "Formula-linked to Channel Unit Economics", "#,##0"),
        ("Overall Paid Conversion Rate", "=B7/B5", "Paid Customers / Clean Signups", "0.00%"),
        ("Active Annual Recurring Revenue (ARR)", "=SUM(Channel_Unit_Economics!P5:P9)", "Active non-churned subscriber ARR", "$#,##0"),
        ("Total 6-Month Acquisition Spend", "=SUM(Channel_Unit_Economics!F5:F9)", "Channel CAC x Signups", "$#,##0"),
        ("EXP-2025-04 Desktop Lift (14d Act.)", summary["experiment"]["segments"]["Desktop"]["activation_14d"]["lift_pp"] / 100.0, "Highly significant (p < 0.0001) — SHIP Desktop", "+0.0%;-0.0%;0.0%"),
        ("EXP-2025-04 Mobile Lift (14d Act.)", summary["experiment"]["segments"]["Mobile Web"]["activation_14d"]["lift_pp"] / 100.0, "Negative + support ticket spike — ROLLBACK Mobile", "+0.0%;-0.0%;0.0%"),
        ("Projected 12-Mo Incremental ARR (Desktop Rollout)", "=AB_Test_Calculator!C15", "Linked to interactive A/B Rollout Calculator", "$#,##0"),
    ]
    for r_offset, (m_name, formula_val, note, num_fmt) in enumerate(kpi_rows, start=5):
        c1 = ws_exec.cell(r_offset, 1, m_name)
        c2 = ws_exec.cell(r_offset, 2, formula_val)
        c3 = ws_exec.cell(r_offset, 3, note)
        c1.font = st["bold_font"]
        c2.font = st["bold_font"]
        c3.font = st["body_font"]
        c2.number_format = num_fmt
        for c in (c1, c2, c3):
            c.border = st["border"]

    # Data Quality Audit Log
    ws_exec["A16"] = "2. Telemetry Data Quality Audit Trail (Raw -> Clean)"
    ws_exec["A16"].font = st["sec_font"]
    dq_headers = ["Table", "Quality Rule Applied", "Rows Affected", "Action"]
    for c_i, h in enumerate(dq_headers, 1):
        cell = ws_exec.cell(17, c_i, h)
        cell.font = st["hdr_font"]
        cell.fill = st["sub_fill"]
        cell.border = st["border"]
    for idx, dq in enumerate(summary["data_quality"], start=18):
        ws_exec.cell(idx, 1, dq["table"]).border = st["border"]
        ws_exec.cell(idx, 2, dq["rule"]).border = st["border"]
        c3 = ws_exec.cell(idx, 3, dq["rows_affected"])
        c3.number_format = "#,##0"
        c3.border = st["border"]
        ws_exec.cell(idx, 4, dq["action"]).border = st["border"]

    # ==================================================================
    # TAB 2: AB_Test_Calculator (Interactive + 2-Way Sensitivity Matrix)
    # ==================================================================
    ws_ab = wb.create_sheet("AB_Test_Calculator")
    ws_ab.merge_cells("A1:H1")
    ws_ab["A1"] = "EXP-2025-04 Interactive Rollout Simulator & 2-Way ARR Sensitivity"
    ws_ab["A1"].font = st["title_font"]
    ws_ab["A1"].fill = st["navy_fill"]
    ws_ab.row_dimensions[1].height = 28

    ws_ab["A3"] = "Rollout Model Inputs (Blue = Editable Assumptions)"
    ws_ab["A3"].font = st["sec_font"]
    for c_i, h in enumerate(["Parameter", "Input / Output", "Notes"], 1):
        cell = ws_ab.cell(4, c_i, h)
        cell.font = st["hdr_font"]
        cell.fill = st["sub_fill"]
        cell.border = st["border"]

    desk_seg = summary["experiment"]["segments"]["Desktop"]
    mob_seg = summary["experiment"]["segments"]["Mobile Web"]
    desktop_share = 0.663
    annual_signups = summary["kpis"]["total_clean_signups"] * 2

    ab_inputs = [
        ("Projected Annual Signups", annual_signups, "#,##0", True, "Annualized from 6-mo clean volume"),
        ("Desktop Traffic Share", desktop_share, "0.0%", True, "Share of signups on Desktop"),
        ("Desktop Annual Signups", "=B5*B6", "#,##0", False, "Eligible rollout volume"),
        ("Control Desktop Paid Conversion %", desk_seg["paid_conversion"]["p_control"] / 100.0, "0.00%", True, "Observed EXP-2025-04 Desktop Control"),
        ("Treatment Desktop Paid Conv. Lift (pp)", desk_seg["paid_conversion"]["lift_pp"] / 100.0, "+0.00%;-0.00%;0.00%", True, "Observed Desktop causal lift"),
        ("New Desktop Paid Conversion %", "=B8+B9", "0.00%", False, "Post-rollout Desktop conversion"),
        ("Blended Paid ARPA (Annual ARR / User)", summary["kpis"]["blended_paid_arr_usd"], "$#,##0", True, "Weighted avg across Starter/Pro/Team"),
        ("Gross Margin %", 0.835, "0.0%", True, "Weighted SaaS gross margin"),
        ("Incremental Paid Customers / Year", "=ROUND(B7*B9,0)", "#,##0", False, "Desktop Signups x Lift (pp)"),
        ("Gross Incremental ARR (12-Mo)", "=B13*B11", "$#,##0", False, "Incremental Customers x ARPA"),
        ("Incremental Gross Profit (12-Mo)", "=B14*B12", "$#,##0", False, "ARR x Gross Margin %"),
    ]
    # Place B15 cleanly for Executive_Summary link (let's put Gross Incremental ARR on C15 too or match cell C15!)
    for r_i, (label, val, nfmt, is_inp, note) in enumerate(ab_inputs, start=5):
        c1 = ws_ab.cell(r_i, 1, label)
        c2 = ws_ab.cell(r_i, 2, val)
        c3 = ws_ab.cell(r_i, 3, note)
        c1.font = st["bold_font"] if not is_inp else st["body_font"]
        c2.font = st["input_font"] if is_inp else st["bold_font"]
        if is_inp:
            c2.fill = st["input_fill"]
        elif r_i >= 14:
            c2.fill = st["accent_fill"]
        c2.number_format = nfmt
        c3.font = st["body_font"]
        for c in (c1, c2, c3):
            c.border = st["border"]

    # Put clean mirror in C15 for Executive_Summary or point Executive_Summary to B14! Let's point Executive_Summary to B14.
    ws_exec["B13"] = "=AB_Test_Calculator!B14"

    # Observed Experiment Scorecard Table
    ws_ab["E3"] = "EXP-2025-04 Verified Experiment Scorecard (SRM Chi2 p = " + str(summary["experiment"]["srm_p_value"]) + ")"
    ws_ab["E3"].font = st["sec_font"]
    sc_hdrs = ["Segment", "Ctrl N", "Treat N", "14d Act Lift (pp)", "Paid Lift (pp)", "Support Guardrail (pp)", "Decision"]
    for idx, h in enumerate(sc_hdrs, start=5):
        cell = ws_ab.cell(4, idx, h)
        cell.font = st["hdr_font"]
        cell.fill = st["sub_fill"]
        cell.border = st["border"]

    for r_idx, (seg_name, decision) in enumerate(
        [("Overall", "MISLEADING (Mixed)"), ("Desktop", "SHIP IMMEDIATELY"), ("Mobile Web", "ROLLBACK / FIX UI")],
        start=5,
    ):
        sdata = summary["experiment"]["segments"][seg_name]
        vals = [
            seg_name,
            sdata["n_control"],
            sdata["n_treatment"],
            sdata["activation_14d"]["lift_pp"] / 100.0,
            sdata["paid_conversion"]["lift_pp"] / 100.0,
            sdata["support_ticket_14d"]["lift_pp"] / 100.0,
            decision,
        ]
        fmts = ["@", "#,##0", "#,##0", "+0.0%;-0.0%;0.0%", "+0.00%;-0.00%;0.00%", "+0.0%;-0.0%;0.0%", "@"]
        for c_off, (v, fm) in enumerate(zip(vals, fmts), start=5):
            cell = ws_ab.cell(r_idx, c_off, v)
            cell.number_format = fm
            cell.border = st["border"]
            cell.font = st["bold_font"] if c_off in (5, 11) else st["body_font"]
            if seg_name == "Desktop":
                cell.fill = st["accent_fill"]
            elif seg_name == "Mobile Web":
                cell.fill = st["warn_fill"]

    # 2-Way Sensitivity Table: Desktop Paid Lift (pp) vs Blended ARPA ($) -> Incremental ARR
    ws_ab["A18"] = "2-Way Sensitivity Matrix: Projected 12-Month Incremental ARR ($)"
    ws_ab["A18"].font = st["sec_font"]
    ws_ab["A19"] = "Lift (pp) \\ ARPA"
    ws_ab["A19"].font = st["hdr_font"]
    ws_ab["A19"].fill = st["sub_fill"]

    arpa_grid = [750, 850, 950, 1050, 1150, 1250]
    lift_grid = [0.015, 0.020, 0.025, 0.030, 0.035, 0.040]
    for j, arpa_v in enumerate(arpa_grid, start=2):
        c = ws_ab.cell(19, j, arpa_v)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.number_format = "$#,##0"
        c.border = st["border"]

    for i, lift_v in enumerate(lift_grid, start=20):
        c_row = ws_ab.cell(i, 1, lift_v)
        c_row.font = st["bold_font"]
        c_row.fill = st["slate_fill"]
        c_row.number_format = "+0.0%;-0.0%;0.0%"
        c_row.border = st["border"]
        for j in range(2, 2 + len(arpa_grid)):
            col_l = get_column_letter(j)
            cell = ws_ab.cell(i, j, f"=ROUND($B$7*$A{i},0)*{col_l}$19")
            cell.number_format = "$#,##0"
            cell.border = st["border"]

    # ==================================================================
    # TAB 3: PLG_Funnel_&_Aha
    # ==================================================================
    ws_fun = wb.create_sheet("PLG_Funnel_&_Aha")
    ws_fun.merge_cells("A1:F1")
    ws_fun["A1"] = "PLG 5-Stage Funnel & Aha-Moment Conversion Multiplier"
    ws_fun["A1"].font = st["title_font"]
    ws_fun["A1"].fill = st["navy_fill"]
    ws_fun.row_dimensions[1].height = 28

    ws_fun["A3"] = "1. Overall 5-Stage PLG Funnel"
    ws_fun["A3"].font = st["sec_font"]
    for idx, h in enumerate(["Funnel Stage", "Users", "% of Signups", "Step Conversion %", "Step Drop-Off %"], 1):
        c = ws_fun.cell(4, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]

    for idx, f_row in enumerate(summary["funnel"], start=5):
        ws_fun.cell(idx, 1, f_row["stage"]).border = st["border"]
        c_u = ws_fun.cell(idx, 2, f_row["users"])
        c_u.number_format = "#,##0"
        c_u.border = st["border"]

        c_pct = ws_fun.cell(idx, 3, f"=B{idx}/$B$5")
        c_pct.number_format = "0.0%"
        c_pct.border = st["border"]

        if idx == 5:
            c_sc = ws_fun.cell(idx, 4, 1.0)
            c_dr = ws_fun.cell(idx, 5, 0.0)
        else:
            c_sc = ws_fun.cell(idx, 4, f"=B{idx}/B{idx-1}")
            c_dr = ws_fun.cell(idx, 5, f"=1-D{idx}")
        c_sc.number_format = "0.0%"
        c_dr.number_format = "0.0%"
        c_sc.border = st["border"]
        c_dr.border = st["border"]

    ws_fun["A12"] = "2. Aha Moment ('Team Invite') Impact on Monetization & Retention"
    ws_fun["A12"].font = st["sec_font"]
    for idx, h in enumerate(["Activation Segment", "Users", "Share of Signups", "Paid Users", "Paid Conversion %", "Day-30 Retention %"], 1):
        c = ws_fun.cell(13, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]

    for idx, a_row in enumerate(summary["aha_segments"], start=14):
        ws_fun.cell(idx, 1, a_row["aha_segment"]).border = st["border"]
        c2 = ws_fun.cell(idx, 2, a_row["users"])
        c2.number_format = "#,##0"
        c2.border = st["border"]
        c3 = ws_fun.cell(idx, 3, f"=B{idx}/SUM($B$14:$B$16)")
        c3.number_format = "0.0%"
        c3.border = st["border"]
        c4 = ws_fun.cell(idx, 4, a_row["paid_users"])
        c4.number_format = "#,##0"
        c4.border = st["border"]
        c5 = ws_fun.cell(idx, 5, f"=D{idx}/B{idx}")
        c5.number_format = "0.00%"
        c5.border = st["border"]
        c6 = ws_fun.cell(idx, 6, a_row["d30_ret_pct"] / 100.0)
        c6.number_format = "0.0%"
        c6.border = st["border"]

    # ==================================================================
    # TAB 4: Cohort_Retention
    # ==================================================================
    ws_coh = wb.create_sheet("Cohort_Retention")
    ws_coh.merge_cells("A1:H1")
    ws_coh["A1"] = "Monthly Signup Cohort Retention Matrix (Days 1 to 90)"
    ws_coh["A1"].font = st["title_font"]
    ws_coh["A1"].fill = st["navy_fill"]
    ws_coh.row_dimensions[1].height = 28

    coh_hdrs = ["Signup Cohort", "Cohort Size", "Day 1", "Day 7", "Day 14", "Day 30", "Day 60", "Day 90"]
    for idx, h in enumerate(coh_hdrs, 1):
        c = ws_coh.cell(4, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]

    for idx, crow in enumerate(summary["cohort_retention"], start=5):
        ws_coh.cell(idx, 1, crow["signup_month"]).border = st["border"]
        c_sz = ws_coh.cell(idx, 2, crow["cohort_size"])
        c_sz.number_format = "#,##0"
        c_sz.border = st["border"]
        for c_off, k in enumerate(["d1_pct", "d7_pct", "d14_pct", "d30_pct", "d60_pct", "d90_pct"], start=3):
            val = crow[k]
            cell = ws_coh.cell(idx, c_off, val / 100.0 if val is not None else None)
            if val is not None:
                cell.number_format = "0.0%"
            cell.border = st["border"]

    ws_coh.conditional_formatting.add(
        "C5:H10",
        ColorScaleRule(
            start_type="min", start_color="FEE2E2",
            mid_type="percentile", mid_value=50, mid_color="FEF3C7",
            end_type="max", end_color="A7F3D0",
        ),
    )

    # ==================================================================
    # TAB 5: Channel_Unit_Economics (Full Formula LTV:CAC Model)
    # ==================================================================
    ws_ue = wb.create_sheet("Channel_Unit_Economics")
    ws_ue.merge_cells("A1:P1")
    ws_ue["A1"] = "Acquisition Channel Unit Economics & LTV:CAC Model (Formula-Driven)"
    ws_ue["A1"].font = st["title_font"]
    ws_ue["A1"].fill = st["navy_fill"]
    ws_ue.row_dimensions[1].height = 28

    ue_hdrs = [
        "Channel", "Signups", "Paid Customers", "Paid Conv %", "CAC / Signup",
        "Total Spend", "CAC / Paid Cust", "Avg MRR", "Gross Margin %",
        "Monthly Churn %", "LTV ($)", "LTV:CAC Ratio", "Payback (Mo)",
        "Paid Churn %", "Realized 6m Rev", "Active ARR"
    ]
    for idx, h in enumerate(ue_hdrs, 1):
        c = ws_ue.cell(4, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]

    for idx, urow in enumerate(summary["unit_economics"], start=5):
        ws_ue.cell(idx, 1, urow["acquisition_channel"]).border = st["border"]
        c2 = ws_ue.cell(idx, 2, urow["signups"]); c2.number_format = "#,##0"; c2.border = st["border"]
        c3 = ws_ue.cell(idx, 3, urow["paid_customers"]); c3.number_format = "#,##0"; c3.border = st["border"]
        c4 = ws_ue.cell(idx, 4, f"=C{idx}/B{idx}"); c4.number_format = "0.00%"; c4.border = st["border"]
        c5 = ws_ue.cell(idx, 5, urow["cac_per_signup_usd"]); c5.number_format = "$#,##0.00"; c5.font = st["input_font"]; c5.fill = st["input_fill"]; c5.border = st["border"]
        c6 = ws_ue.cell(idx, 6, f"=B{idx}*E{idx}"); c6.number_format = "$#,##0"; c6.border = st["border"]
        c7 = ws_ue.cell(idx, 7, f"=F{idx}/C{idx}"); c7.number_format = "$#,##0.00"; c7.border = st["border"]
        c8 = ws_ue.cell(idx, 8, urow["avg_mrr_usd"]); c8.number_format = "$#,##0.00"; c8.border = st["border"]
        c9 = ws_ue.cell(idx, 9, urow["gross_margin_pct"] / 100.0); c9.number_format = "0.0%"; c9.border = st["border"]
        c10 = ws_ue.cell(idx, 10, urow["monthly_churn_pct"] / 100.0); c10.number_format = "0.00%"; c10.border = st["border"]
        c11 = ws_ue.cell(idx, 11, f"=(H{idx}*I{idx})/J{idx}"); c11.number_format = "$#,##0"; c11.font = st["bold_font"]; c11.border = st["border"]
        c12 = ws_ue.cell(idx, 12, f"=K{idx}/G{idx}"); c12.number_format = "0.00\"x\""; c12.font = st["bold_font"]; c12.border = st["border"]
        c13 = ws_ue.cell(idx, 13, f"=G{idx}/(H{idx}*I{idx})"); c13.number_format = "0.0"; c13.border = st["border"]
        c14 = ws_ue.cell(idx, 14, urow["paid_churn_pct"] / 100.0); c14.number_format = "0.0%"; c14.border = st["border"]
        c15 = ws_ue.cell(idx, 15, urow["realized_revenue_usd"]); c15.number_format = "$#,##0"; c15.border = st["border"]
        c16 = ws_ue.cell(idx, 16, urow["active_arr_usd"]); c16.number_format = "$#,##0"; c16.font = st["bold_font"]; c16.border = st["border"]

    # Totals row on row 10
    ws_ue.cell(10, 1, "Portfolio Total / Avg").font = st["bold_font"]
    for col_i, formula, fmt in [
        (2, "=SUM(B5:B9)", "#,##0"),
        (3, "=SUM(C5:C9)", "#,##0"),
        (4, "=C10/B10", "0.00%"),
        (6, "=SUM(F5:F9)", "$#,##0"),
        (7, "=F10/C10", "$#,##0.00"),
        (15, "=SUM(O5:O9)", "$#,##0"),
        (16, "=SUM(P5:P9)", "$#,##0"),
    ]:
        cell = ws_ue.cell(10, col_i, formula)
        cell.font = st["bold_font"]
        cell.number_format = fmt
        cell.border = st["top_bottom"]

    for ws in wb.worksheets:
        _auto_fit(ws)

    out_path = DELIVERABLES_DIR / "PulseFlow_SaaS_Growth_and_AB_Model.xlsx"
    wb.save(out_path)
    print(f"Saved formula-driven Excel model -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_excel_workbook()
