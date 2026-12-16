"""Shared constants, unit economics assumptions, and consulting design tokens."""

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
RANDOM_SEED = 2025

# Analysis observation window (6 months: Jan 1 – Jun 30, 2025; retention observed through Jul 31)
START_DATE = "2025-01-01"
SIGNUP_END_DATE = "2025-06-30"
OBS_END_DATE = "2025-07-31"

# Experiment window: EXP-2025-04 (Guided Interactive Onboarding Checklist)
EXP_ID = "EXP-2025-04"
EXP_START_DATE = "2025-04-01"
EXP_END_DATE = "2025-05-31"

# SaaS Subscription Plan Catalog (USD / month)
PLANS = {
    "Starter": {"mrr": 29.0, "gross_margin": 0.80},
    "Pro": {"mrr": 79.0, "gross_margin": 0.84},
    "Team": {"mrr": 199.0, "gross_margin": 0.87},
}

# Blended / Channel Acquisition Cost Benchmarks (USD per signup)
CHANNEL_CAC_PER_SIGNUP = {
    "Organic / SEO": 8.50,
    "Product-Led Viral": 4.20,
    "Paid Search": 28.00,
    "Paid Social": 34.00,
    "Outbound Sales": 62.00,
}

# Funnel stages in canonical order
FUNNEL_STAGES = [
    "signup",
    "workspace_created",
    "first_key_action",
    "team_invite_sent",
    "trial_converted",
]

FUNNEL_STAGE_LABELS = {
    "signup": "1. Signup",
    "workspace_created": "2. Workspace Created",
    "first_key_action": "3. Activated (First Key Action)",
    "team_invite_sent": "4. Aha Moment (Team Invite)",
    "trial_converted": "5. Paid Conversion",
}

# Retention checkpoints (days post-signup)
RETENTION_DAYS = [1, 7, 14, 30, 60, 90]

# Executive Palette (Product & Growth Analytics Theme)
PALETTE = {
    "navy": "#0F172A",
    "deep_blue": "#1E3A8A",
    "indigo": "#4F46E5",
    "teal": "#0D9488",
    "cyan": "#06B6D4",
    "amber": "#D97706",
    "coral": "#E11D48",
    "emerald": "#059669",
    "slate": "#475569",
    "light_gray": "#F8FAFC",
    "border_gray": "#CBD5E1",
    "white": "#FFFFFF",
}
