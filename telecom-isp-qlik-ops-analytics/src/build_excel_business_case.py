"""Build a formula-driven 5-tab Excel Business Case & Systems RCA workbook.

Generates deliverables/Telecom_ISP_Business_Case_and_RCA_Model.xlsx with live
Excel formulas, a 3-Year ROI/Payback model, a 2-way sensitivity matrix,
and reconciled root-cause tabs across Provisioning, Node SLAs, and Circles.
"""

from __future__ import annotations

import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from src.config import DATA_PROCESSED_DIR, DELIVERABLES_DIR


def _styles() -> dict:
    thin = Side(style="thin", color="CBD5E1")
    med = Side(style="medium", color="0F172A")
    return {
        "navy_fill": PatternFill("solid", fgColor="0F172A"),
        "sub_fill": PatternFill("solid", fgColor="1E3A8A"),
        "qlik_fill": PatternFill("solid", fgColor="ECFDF5"),
        "input_fill": PatternFill("solid", fgColor="DBEAFE"),
        "warn_fill": PatternFill("solid", fgColor="FFF1F2"),
        "slate_fill": PatternFill("solid", fgColor="F1F5F9"),
        "title_font": Font(name="Calibri", size=14, bold=True, color="FFFFFF"),
        "sec_font": Font(name="Calibri", size=11, bold=True, color="0F172A"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "body_font": Font(name="Calibri", size=10, color="0F172A"),
        "bold_font": Font(name="Calibri", size=10, bold=True, color="0F172A"),
        "input_font": Font(name="Calibri", size=10, bold=True, color="1D4ED8"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "top_bottom": Border(top=med, bottom=med),
    }


def _auto_fit(ws, min_w: int = 12, max_w: int = 40) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            if cell.value is not None and not str(cell.value).startswith("="):
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(min_w, min(max_w, max_len + 4))


def build_excel_model() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    wb = openpyxl.Workbook()
    st = _styles()
    k = s["kpis"]

    # ==================================================================
    # TAB 1: Executive_Summary
    # ==================================================================
    ws_exec = wb.active
    ws_exec.title = "Executive_Summary"
    ws_exec.merge_cells("A1:E1")
    ws_exec["A1"] = "Telecom / ISP Billing Leakage, Network SLA & Churn Root-Cause Business Case"
    ws_exec["A1"].font = st["title_font"]
    ws_exec["A1"].fill = st["navy_fill"]
    ws_exec["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_exec.row_dimensions[1].height = 30

    ws_exec["A3"] = "1. Operational & Financial Baseline (Formula-Linked)"
    ws_exec["A3"].font = st["sec_font"]
    for idx, h in enumerate(["Metric", "Value", "Analytical Context"], 1):
        c = ws_exec.cell(4, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]

    kpi_rows = [
        ("Clean Subscribers Analyzed", "=SUM(RC1_Provisioning_Sync!B5:B7)", "12,405 raw cleaned of 145 retries & 260 NOC test accts", "#,##0"),
        ("Overall Subscriber Churn %", k["overall_churn_pct"] / 100.0, f"{k['churned_subscribers']:,} churned accounts", "0.00%"),
        ("Active Annual Recurring Revenue (ARR)", "=SUM(Circle_&_Plan_Scorecard!G5:G10)", "Live recurring subscriber base", "$#,##0"),
        ("Churned ARR Lost (6-Mo Cohort)", "=SUM(RC1_Provisioning_Sync!G5:G7)", "Annualized ARR lost from churned accounts", "$#,##0"),
        ("Premature Billing Overcharge (6 Mo)", k["premature_overcharge_6mo_usd"], "Order Date vs ONT_Provisioned sync defect", "$#,##0"),
        ("Duplicate CRM/Billing Credit Leakage (6 Mo)", k["duplicate_credit_leak_6mo_usd"], "Unlinked manual + automated SLA credits", "$#,##0"),
        ("Total Proposed Systems CapEx", "=Business_Case_ROI_Model!B8", "3 systems & network initiatives combined", "$#,##0"),
        ("Net Annualized Financial Benefit", "=Business_Case_ROI_Model!E8", "After $50K/yr ongoing systems OpEx", "$#,##0"),
        ("Blended Payback Period (Months)", "=Business_Case_ROI_Model!F8", "CapEx / (Net Annual Benefit / 12)", "0.0"),
        ("3-Year Net Value (ROI %)", "=Business_Case_ROI_Model!G8", "Cumulative 36-month net return", "$#,##0"),
    ]
    for r_i, (m, val, note, fmt) in enumerate(kpi_rows, start=5):
        c1 = ws_exec.cell(r_i, 1, m); c1.font = st["bold_font"]; c1.border = st["border"]
        c2 = ws_exec.cell(r_i, 2, val); c2.font = st["bold_font"]; c2.number_format = fmt; c2.border = st["border"]
        c3 = ws_exec.cell(r_i, 3, note); c3.font = st["body_font"]; c3.border = st["border"]
        if r_i >= 12:
            c2.fill = st["qlik_fill"]

    ws_exec["A17"] = "2. Data Hygiene & SQL Reconciliation Audit"
    ws_exec["A17"].font = st["sec_font"]
    for idx, h in enumerate(["Table", "Cleaning Rule", "Rows Affected", "Action"], 1):
        c = ws_exec.cell(18, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]
    for idx, dq in enumerate(s["data_quality"], start=19):
        ws_exec.cell(idx, 1, dq["table"]).border = st["border"]
        ws_exec.cell(idx, 2, dq["rule"]).border = st["border"]
        c3 = ws_exec.cell(idx, 3, dq["rows_affected"]); c3.number_format = "#,##0"; c3.border = st["border"]
        ws_exec.cell(idx, 4, dq["action"]).border = st["border"]

    # ==================================================================
    # TAB 2: Business_Case_ROI_Model
    # ==================================================================
    ws_bc = wb.create_sheet("Business_Case_ROI_Model")
    ws_bc.merge_cells("A1:H1")
    ws_bc["A1"] = "Proposed Systems & Operations Solutions — 3-Year Business Case ROI Model"
    ws_bc["A1"].font = st["title_font"]
    ws_bc["A1"].fill = st["navy_fill"]
    ws_bc.row_dimensions[1].height = 28

    ws_bc["A3"] = "1. Solution Portfolio Financial Summary (Blue = Editable Investment / Benefit Inputs)"
    ws_bc["A3"].font = st["sec_font"]
    bc_hdrs = [
        "Proposed System / Process Solution", "1-Time CapEx ($)", "Annual OpEx ($)",
        "Gross Annual Benefit ($)", "Net Annual Benefit ($)", "Payback (Mo)",
        "3-Year Net Value ($)", "3-Year ROI %"
    ]
    for idx, h in enumerate(bc_hdrs, 1):
        c = ws_bc.cell(4, idx, h)
        c.font = st["hdr_font"]
        c.fill = st["sub_fill"]
        c.border = st["border"]

    for idx, sol in enumerate(s["business_case"]["solutions"], start=5):
        ws_bc.cell(idx, 1, sol["name"]).border = st["border"]
        c2 = ws_bc.cell(idx, 2, sol["capex_usd"]); c2.number_format = "$#,##0"; c2.fill = st["input_fill"]; c2.font = st["input_font"]; c2.border = st["border"]
        c3 = ws_bc.cell(idx, 3, sol["opex_annual_usd"]); c3.number_format = "$#,##0"; c3.fill = st["input_fill"]; c3.font = st["input_font"]; c3.border = st["border"]
        c4 = ws_bc.cell(idx, 4, sol["gross_annual_benefit_usd"]); c4.number_format = "$#,##0"; c4.fill = st["input_fill"]; c4.font = st["input_font"]; c4.border = st["border"]
        c5 = ws_bc.cell(idx, 5, f"=D{idx}-C{idx}"); c5.number_format = "$#,##0"; c5.font = st["bold_font"]; c5.border = st["border"]
        c6 = ws_bc.cell(idx, 6, f"=B{idx}/(E{idx}/12)"); c6.number_format = "0.0"; c6.border = st["border"]
        c7 = ws_bc.cell(idx, 7, f"=(3*E{idx})-B{idx}"); c7.number_format = "$#,##0"; c7.font = st["bold_font"]; c7.fill = st["qlik_fill"]; c7.border = st["border"]
        c8 = ws_bc.cell(idx, 8, f"=G{idx}/B{idx}"); c8.number_format = "0.0%"; c8.font = st["bold_font"]; c8.border = st["border"]

    ws_bc.cell(8, 1, "Total Blended Program").font = st["bold_font"]
    for col_i, f_str, fmt in [
        (2, "=SUM(B5:B7)", "$#,##0"),
        (3, "=SUM(C5:C7)", "$#,##0"),
        (4, "=SUM(D5:D7)", "$#,##0"),
        (5, "=D8-C8", "$#,##0"),
        (6, "=B8/(E8/12)", "0.0"),
        (7, "=(3*E8)-B8", "$#,##0"),
        (8, "=G8/B8", "0.0%"),
    ]:
        c = ws_bc.cell(8, col_i, f_str)
        c.font = st["bold_font"]
        c.number_format = fmt
        c.border = st["top_bottom"]

    # 2-Way Sensitivity Matrix: Benefit Capture Realization % vs CapEx Overrun Multiplier -> 3-Year Net Value
    ws_bc["A11"] = "2. 2-Way Sensitivity Matrix: 3-Year Net Value ($) — Benefit Realization % vs. CapEx Multiplier"
    ws_bc["A11"].font = st["sec_font"]
    ws_bc["A12"] = "Realization % \\ CapEx Mult."
    ws_bc["A12"].font = st["hdr_font"]
    ws_bc["A12"].fill = st["sub_fill"]

    cap_mults = [0.85, 1.00, 1.15, 1.30, 1.50]
    real_pcts = [0.60, 0.75, 0.90, 1.00, 1.15]
    for j, cm in enumerate(cap_mults, start=2):
        c = ws_bc.cell(12, j, cm)
        c.font = st["hdr_font"]; c.fill = st["sub_fill"]; c.number_format = "0%"; c.border = st["border"]
    for i, rp in enumerate(real_pcts, start=13):
        cr = ws_bc.cell(i, 1, rp)
        cr.font = st["bold_font"]; cr.fill = st["slate_fill"]; cr.number_format = "0%"; cr.border = st["border"]
        for j in range(2, 2 + len(cap_mults)):
            col_l = get_column_letter(j)
            cell = ws_bc.cell(i, j, f"=3*(($D$8*$A{i})-$C$8)-($B$8*{col_l}$12)")
            cell.number_format = "$#,##0"
            cell.border = st["border"]

    # ==================================================================
    # TAB 3: RC1_Provisioning_Sync
    # ==================================================================
    ws_rc1 = wb.create_sheet("RC1_Provisioning_Sync")
    ws_rc1.merge_cells("A1:G1")
    ws_rc1["A1"] = "Root Cause #1: Order-Date vs. ONT_Provisioned Billing Sync Defect"
    ws_rc1["A1"].font = st["title_font"]; ws_rc1["A1"].fill = st["navy_fill"]
    ws_rc1.row_dimensions[1].height = 28

    for idx, h in enumerate(["Provisioning Bucket", "Subscribers", "Billing Bug %", "Billing Dispute %", "Churn %", "Avg Overcharge ($)", "Churned ARR Lost ($)"], 1):
        c = ws_rc1.cell(4, idx, h); c.font = st["hdr_font"]; c.fill = st["sub_fill"]; c.border = st["border"]
    for idx, r in enumerate(s["rc1_provisioning"]["buckets"], start=5):
        ws_rc1.cell(idx, 1, r["prov_bucket"]).border = st["border"]
        c2 = ws_rc1.cell(idx, 2, r["subscribers"]); c2.number_format = "#,##0"; c2.border = st["border"]
        c3 = ws_rc1.cell(idx, 3, r["billing_bug_pct"] / 100.0); c3.number_format = "0.0%"; c3.border = st["border"]
        c4 = ws_rc1.cell(idx, 4, r["dispute_pct"] / 100.0); c4.number_format = "0.0%"; c4.border = st["border"]
        c5 = ws_rc1.cell(idx, 5, r["churn_pct"] / 100.0); c5.number_format = "0.0%"; c5.border = st["border"]
        c6 = ws_rc1.cell(idx, 6, r["avg_overcharge_usd"]); c6.number_format = "$#,##0.00"; c6.border = st["border"]
        c7 = ws_rc1.cell(idx, 7, r["churned_arr_lost_usd"]); c7.number_format = "$#,##0"; c7.border = st["border"]

    # ==================================================================
    # TAB 4: RC2_Node_SLA_Pareto
    # ==================================================================
    ws_rc2 = wb.create_sheet("RC2_Node_SLA_Pareto")
    ws_rc2.merge_cells("A1:K1")
    ws_rc2["A1"] = "Root Cause #2: Top 15 Fiber OLT Nodes Ranked by Downtime & Credit Leakage"
    ws_rc2["A1"].font = st["title_font"]; ws_rc2["A1"].fill = st["navy_fill"]
    ws_rc2.row_dimensions[1].height = 28

    n_hdrs = ["Rank", "Node ID", "Node Name", "Circle", "Hardware", "Util %", "Incidents", "SLA Breaches", "Downtime Hrs", "Churn %", "Total Credits ($)"]
    for idx, h in enumerate(n_hdrs, 1):
        c = ws_rc2.cell(4, idx, h); c.font = st["hdr_font"]; c.fill = st["sub_fill"]; c.border = st["border"]
    for idx, nd in enumerate(s["rc2_nodes_and_credits"]["top15_nodes"], start=5):
        vals = [
            nd["downtime_rank"], nd["node_id"], nd["node_name"], nd["circle"], nd["hardware_gen"],
            nd["capacity_util_pct"] / 100.0, nd["incidents"], nd["sla_breaches"], nd["downtime_hrs"],
            nd["churn_pct"] / 100.0, nd["total_credits_usd"],
        ]
        fmts = ["0", "@", "@", "@", "@", "0.0%", "#,##0", "#,##0", "#,##0.0", "0.0%", "$#,##0"]
        for c_i, (v, fm) in enumerate(zip(vals, fmts), 1):
            c = ws_rc2.cell(idx, c_i, v); c.number_format = fm; c.border = st["border"]
            if nd["is_hotspot_design"] == 1:
                c.fill = st["warn_fill"]

    # ==================================================================
    # TAB 5: Circle_&_Plan_Scorecard
    # ==================================================================
    ws_cp = wb.create_sheet("Circle_&_Plan_Scorecard")
    ws_cp.merge_cells("A1:G1")
    ws_cp["A1"] = "Telecom Circle & Plan Tier Revenue Assurance Scorecard"
    ws_cp["A1"].font = st["title_font"]; ws_cp["A1"].fill = st["navy_fill"]
    ws_cp.row_dimensions[1].height = 28

    ws_cp["A3"] = "1. Telecom Circle Performance"
    ws_cp["A3"].font = st["sec_font"]
    for idx, h in enumerate(["Circle", "Subscribers", "Delayed Prov %", "Churn %", "Net Collected ($)", "Dup Credit Leak ($)", "Active ARR ($)"], 1):
        c = ws_cp.cell(4, idx, h); c.font = st["hdr_font"]; c.fill = st["sub_fill"]; c.border = st["border"]
    for idx, cr in enumerate(s["circles"], start=5):
        ws_cp.cell(idx, 1, cr["circle"]).border = st["border"]
        c2 = ws_cp.cell(idx, 2, cr["subscribers"]); c2.number_format = "#,##0"; c2.border = st["border"]
        c3 = ws_cp.cell(idx, 3, cr["delayed_prov_pct"] / 100.0); c3.number_format = "0.0%"; c3.border = st["border"]
        c4 = ws_cp.cell(idx, 4, cr["churn_pct"] / 100.0); c4.number_format = "0.0%"; c4.border = st["border"]
        c5 = ws_cp.cell(idx, 5, cr["net_collected_usd"]); c5.number_format = "$#,##0"; c5.border = st["border"]
        c6 = ws_cp.cell(idx, 6, cr["dup_credit_leak_usd"]); c6.number_format = "$#,##0"; c6.border = st["border"]
        c7 = ws_cp.cell(idx, 7, cr["active_arr_usd"]); c7.number_format = "$#,##0"; c7.border = st["border"]

    ws_cp["A13"] = "2. Plan Tier Revenue Assurance"
    ws_cp["A13"].font = st["sec_font"]
    for idx, h in enumerate(["Plan Name", "Segment", "Subscribers", "ARPU ($)", "Churn %", "Net Collected ($)", "Churned ARR Lost ($)"], 1):
        c = ws_cp.cell(14, idx, h); c.font = st["hdr_font"]; c.fill = st["sub_fill"]; c.border = st["border"]
    for idx, pl in enumerate(s["plans"], start=15):
        ws_cp.cell(idx, 1, pl["plan_name"]).border = st["border"]
        ws_cp.cell(idx, 2, pl["segment"]).border = st["border"]
        c3 = ws_cp.cell(idx, 3, pl["subscribers"]); c3.number_format = "#,##0"; c3.border = st["border"]
        c4 = ws_cp.cell(idx, 4, pl["arpu_usd"]); c4.number_format = "$#,##0"; c4.border = st["border"]
        c5 = ws_cp.cell(idx, 5, pl["churn_pct"] / 100.0); c5.number_format = "0.0%"; c5.border = st["border"]
        c6 = ws_cp.cell(idx, 6, pl["net_collected_usd"]); c6.number_format = "$#,##0"; c6.border = st["border"]
        c7 = ws_cp.cell(idx, 7, pl["churned_arr_lost_usd"]); c7.number_format = "$#,##0"; c7.border = st["border"]

    for ws in wb.worksheets:
        _auto_fit(ws)

    out_path = DELIVERABLES_DIR / "Telecom_ISP_Business_Case_and_RCA_Model.xlsx"
    wb.save(out_path)
    print(f"Saved Telecom Excel Business Case -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_excel_model()
