"""Create and save notebooks/01_ipl_sponsorship_valuation.ipynb using nbformat."""

from __future__ import annotations

import nbformat as nbf
from src.config import NOTEBOOKS_DIR


def main() -> None:
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    nb = nbf.v4.new_notebook()

    cells = [
        nbf.v4.new_markdown_cell(
            "# IPL Sponsorship Value Analysis — Nielsen Sports–Style Valuation & Commercial Strategy\n\n"
            "**Business Objective:** Evaluate whether IPL franchise sponsorship fees reflect true cross-platform media value across **Linear TV**, **OTT Streaming**, and **Earned Social**, and build actionable commercial recommendations for both **Brand Sponsors** and **IPL Rights Holders**.\n\n"
            "### Analytical Framework (SCR)\n"
            "- **Situation:** ₹606.9 Cr in annual sponsorship spend across 28 contracts, 10 franchises, and 74 season matches.\n"
            "- **Complication:** Legacy flat-fee pricing ignores visual clutter, playoff variance, and digital bundling—creating wide ROI dispersion.\n"
            "- **Resolution:** Quantify Quality-Adjusted Equivalent Media Value (EMV), Blended CPM, and CPE to optimize kit mix, playoff escalators, and digital IP bundles."
        ),
        nbf.v4.new_code_cell(
            "import json\n"
            "import sqlite3\n"
            "from pathlib import Path\n"
            "import pandas as pd\n"
            "import numpy as np\n"
            "from scipy import stats\n"
            "from IPython.display import Image, display\n\n"
            "ROOT = Path('..').resolve()\n"
            "conn = sqlite3.connect(ROOT / 'sql' / 'ipl_sponsorship.db')\n"
            "sponsor_df = pd.read_csv(ROOT / 'data' / 'processed' / 'sponsor_valuation_summary.csv')\n"
            "asset_df = pd.read_csv(ROOT / 'data' / 'processed' / 'asset_tier_summary.csv')\n"
            "franchise_df = pd.read_csv(ROOT / 'data' / 'processed' / 'franchise_valuation_summary.csv')\n"
            "stats_json = json.loads((ROOT / 'data' / 'processed' / 'statistical_tests.json').read_text())\n\n"
            "print('Portfolio Totals:', json.dumps(stats_json['portfolio_totals'], indent=2))"
        ),
        nbf.v4.new_markdown_cell("## 1. SQL Reconciliation & Asset Tier Economics"),
        nbf.v4.new_code_cell(
            "asset_sql = pd.read_sql_query('''\n"
            "SELECT asset_name, COUNT(*) AS contracts,\n"
            "       ROUND(AVG(annual_fee_cr), 2) AS avg_fee_cr,\n"
            "       ROUND(AVG(total_emv_cr), 2) AS avg_emv_cr,\n"
            "       ROUND(AVG(avg_quality_index), 1) AS avg_qi,\n"
            "       ROUND(AVG(roi_multiple), 2) AS avg_roi,\n"
            "       ROUND(AVG(blended_cpm_inr), 1) AS avg_cpm_inr,\n"
            "       ROUND(AVG(cpe_inr), 1) AS avg_cpe_inr\n"
            "FROM v_sponsor_valuation_summary\n"
            "GROUP BY asset_name\n"
            "ORDER BY avg_roi DESC;\n"
            "''', conn)\n"
            "asset_sql"
        ),
        nbf.v4.new_code_cell(
            "display(Image(filename=str(ROOT / 'deliverables' / 'charts' / '01_roi_by_asset_tier.png')))"
        ),
        nbf.v4.new_markdown_cell("## 2. Undervalued Bargains vs. Overpriced Contracts"),
        nbf.v4.new_code_cell(
            "cols = ['brand_name', 'franchise_id', 'asset_name', 'annual_fee_cr', 'total_emv_cr', 'roi_multiple', 'blended_cpm_inr', 'deal_verdict']\n"
            "print('--- Top 5 High-ROI Bargains ---')\n"
            "display(sponsor_df[cols].head(5))\n"
            "print('--- Bottom 5 Overpriced / Under-Leveraged ---')\n"
            "display(sponsor_df[cols].tail(5))"
        ),
        nbf.v4.new_code_cell(
            "display(Image(filename=str(ROOT / 'deliverables' / 'charts' / '02_sponsor_value_matrix.png')))"
        ),
        nbf.v4.new_markdown_cell("## 3. Statistical Hypothesis Testing: Playoff Uplift & Digital Bundling"),
        nbf.v4.new_code_cell(
            "print('Playoff vs League EMV Test:', json.dumps(stats_json['playoff_vs_league_emv'], indent=2))\n"
            "print('Digital Bundling vs Unbundled Test:', json.dumps(stats_json['digital_bundle_vs_unbundled'], indent=2))\n"
            "display(Image(filename=str(ROOT / 'deliverables' / 'charts' / '05_playoff_uplift_distribution.png')))"
        ),
        nbf.v4.new_markdown_cell("## 4. Franchise Commercial Yield & Category Clutter"),
        nbf.v4.new_code_cell(
            "display(franchise_df[['franchise_id', 'franchise_name', 'market_tier', 'made_playoffs', 'total_sponsorship_rev_cr', 'total_emv_delivered_cr', 'emv_to_fee_ratio', 'avg_blended_cpm_inr']])\n"
            "display(Image(filename=str(ROOT / 'deliverables' / 'charts' / '04_franchise_reach_vs_yield.png')))\n"
            "display(Image(filename=str(ROOT / 'deliverables' / 'charts' / '06_category_saturation_vs_brand_lift.png')))"
        ),
    ]

    nb["cells"] = cells
    out_path = NOTEBOOKS_DIR / "01_ipl_sponsorship_valuation.ipynb"
    nbf.write(nb, out_path)
    print(f"Saved notebook to {out_path}")


if __name__ == "__main__":
    main()
