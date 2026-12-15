"""Shared constants, Nielsen-style valuation parameters, and design tokens."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
DELIVERABLES_DIR = PROJECT_ROOT / "deliverables"
CHARTS_DIR = DELIVERABLES_DIR / "charts"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Reproducibility seed
RANDOM_SEED = 42

# Nielsen-style Valuation Benchmark Constants (INR)
# 1 Crore = 10,000,000 INR
TV_30S_SPOT_BENCHMARK_INR = 2_450_000.0   # ₹24.5 Lakhs per 30s spot at 35M TV reach
TV_BENCHMARK_REACH_M = 35.0
OTT_CPM_BENCHMARK_INR = 210.0             # ₹210 CPM for CTV/OTT sports stream
SOCIAL_CPE_BENCHMARK_INR = 18.0           # ₹18 benchmark earned Cost Per Engagement

# ROI Verdict Thresholds
ROI_HIGH_BARGAIN_MIN = 2.00               # >= 2.00x = High-ROI / Undervalued Asset
ROI_FAIR_MIN = 1.35                       # 1.35x - 1.99x = Fair Market Value
# < 1.35x = Overpriced / Under-Leveraged

# Corporate Consulting Color Palette (Nielsen / McKinsey inspired)
PALETTE = {
    "navy": "#0B1F3A",
    "deep_blue": "#143A66",
    "teal": "#008B8B",
    "bright_teal": "#00B4D8",
    "amber": "#E09F3E",
    "coral": "#D1495B",
    "emerald": "#2A9D8F",
    "slate": "#4A5568",
    "light_gray": "#F4F6F9",
    "border_gray": "#CBD5E1",
    "white": "#FFFFFF",
}
