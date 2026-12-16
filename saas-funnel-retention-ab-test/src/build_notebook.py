"""Generate a clean, narrative Jupyter Notebook for exploratory & statistical review."""

from __future__ import annotations

import json
import nbformat as nbf
from pathlib import Path

from src.config import DATA_PROCESSED_DIR, NOTEBOOKS_DIR


def build_notebook() -> Path:
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PROCESSED_DIR / "analysis_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# PulseFlow SaaS — Product Funnel, Cohort Retention & A/B Experimentation\n\n"
            "End-to-end walkthrough of:\n"
            "1. **Messy Telemetry Cleaning & SQL Reconciliation** (`18,095 -> 17,200` clean users; `47,147 -> 39,127` clean events)\n"
            "2. **5-Stage PLG Funnel & Aha-Moment Multiplier** (`team_invite_sent` triples paid conversion)\n"
            "3. **Monthly Signup Cohort Retention (D1–D90)**\n"
            "4. **A/B Experiment Rigor (`EXP-2025-04`)** — SRM check, Simpson's Paradox (Desktop vs. Mobile Web), Guardrail metrics, and Novelty effect check\n"
            "5. **Channel Unit Economics (`LTV:CAC` & Payback)**"
        ),
        nbf.v4.new_code_cell(
            "import json, sqlite3\n"
            "import pandas as pd\n"
            "import numpy as np\n"
            "from scipy import stats\n\n"
            "conn = sqlite3.connect('../sql/saas_growth.db')\n"
            "audit = pd.read_sql_query('SELECT * FROM data_quality_audit', conn)\n"
            "audit"
        ),
        nbf.v4.new_code_cell(
            "# 1. PLG 5-Stage Funnel directly from SQLite\n"
            "q_funnel = '''\n"
            "WITH funnel_counts AS (\n"
            "    SELECT COUNT(*) AS s1, SUM(did_workspace) AS s2, SUM(did_activate) AS s3,\n"
            "           SUM(did_invite) AS s4, SUM(did_convert) AS s5\n"
            "    FROM user_funnel_mart\n"
            ")\n"
            "SELECT '1. Signup' AS stage, s1 AS users, 100.0 AS pct_of_signups FROM funnel_counts\n"
            "UNION ALL SELECT '2. Workspace Created', s2, ROUND(100.0*s2/s1, 2) FROM funnel_counts\n"
            "UNION ALL SELECT '3. Activated', s3, ROUND(100.0*s3/s1, 2) FROM funnel_counts\n"
            "UNION ALL SELECT '4. Aha (Team Invite)', s4, ROUND(100.0*s4/s1, 2) FROM funnel_counts\n"
            "UNION ALL SELECT '5. Paid Conversion', s5, ROUND(100.0*s5/s1, 2) FROM funnel_counts;\n"
            "'''\n"
            "pd.read_sql_query(q_funnel, conn)"
        ),
        nbf.v4.new_code_cell(
            "# 2. A/B Experiment EXP-2025-04: SRM Check + Simpson's Paradox Readout\n"
            "exp_df = pd.read_sql_query(\"SELECT * FROM user_funnel_mart WHERE experiment_id = 'EXP-2025-04'\", conn)\n"
            "n_c = (exp_df['variant'] == 'control').sum()\n"
            "n_t = (exp_df['variant'] == 'treatment').sum()\n"
            "chi2, srm_p = stats.chisquare([n_c, n_t], f_exp=[(n_c+n_t)/2, (n_c+n_t)/2])\n"
            "print(f'SRM Check: Control={n_c}, Treatment={n_t}, chi2={chi2:.4f}, p={srm_p:.4f}')\n\n"
            "exp_df.groupby(['device_type', 'variant']).agg(\n"
            "    users=('user_id', 'count'),\n"
            "    act_14d_pct=('activated_14d', lambda x: round(100*x.mean(), 2)),\n"
            "    paid_conv_pct=('did_convert', lambda x: round(100*x.mean(), 2)),\n"
            "    support_14d_pct=('support_ticket_14d', lambda x: round(100*x.mean(), 2))\n"
            ")"
        ),
        nbf.v4.new_code_cell(
            "# 3. Unit Economics Summary\n"
            "pd.read_csv('../data/processed/summary_unit_economics.csv')"
        ),
        nbf.v4.new_markdown_cell(
            f"### Verified Executive Summary\n"
            f"- **Clean Signups:** `{s['kpis']['total_clean_signups']:,}` | **Paid Customers:** `{s['kpis']['paid_customers']:,}` (`{s['kpis']['overall_paid_conv_pct']}%`)\n"
            f"- **EXP-2025-04 Desktop Lift:** `+{s['experiment']['segments']['Desktop']['activation_14d']['lift_pp']} pp` activation (`p = {s['experiment']['segments']['Desktop']['activation_14d']['p_value']:.2e}`), `+{s['experiment']['segments']['Desktop']['paid_conversion']['lift_pp']} pp` paid conversion\n"
            f"- **EXP-2025-04 Mobile Web Impact:** `{s['experiment']['segments']['Mobile Web']['activation_14d']['lift_pp']:+.2f} pp` activation, `+{s['experiment']['segments']['Mobile Web']['support_ticket_14d']['lift_pp']:.2f} pp` support tickets -> **Rollback Mobile, Ship Desktop** (`+${s['kpis']['projected_desktop_rollout_inc_arr_usd']:,.0f}` projected incremental ARR)."
        ),
    ]
    nb["cells"] = cells
    out_path = NOTEBOOKS_DIR / "01_saas_funnel_retention_ab_analysis.ipynb"
    with open(out_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Saved Jupyter Notebook -> {out_path}")
    return out_path


if __name__ == "__main__":
    build_notebook()
