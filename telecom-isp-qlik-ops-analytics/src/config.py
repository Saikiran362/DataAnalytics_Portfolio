"""Shared constants, Telecom/ISP SLA benchmarks, business case assumptions & palette."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SQL_DIR = PROJECT_ROOT / "sql"
QLIK_DIR = PROJECT_ROOT / "qlik"
DOCS_DIR = PROJECT_ROOT / "docs"
DELIVERABLES_DIR = PROJECT_ROOT / "deliverables"
CHARTS_DIR = DELIVERABLES_DIR / "charts"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"

RANDOM_SEED = 2026

# Observation Window: Jan 1, 2025 – Jun 30, 2025 (Churn & billing tracked through Jul 31, 2025)
START_DATE = "2025-01-01"
ORDER_END_DATE = "2025-06-30"
OBS_END_DATE = "2025-07-31"

# Broadband & Enterprise Plans Catalog
PLANS_CATALOG = [
    {"plan_id": "PLN-101", "plan_name": "Home Fiber 100", "segment": "Consumer", "arpu_usd": 39.0, "gross_margin": 0.72, "target_prov_hrs": 48, "sla_uptime_pct": 99.0},
    {"plan_id": "PLN-102", "plan_name": "Home Fiber 300", "segment": "Consumer", "arpu_usd": 59.0, "gross_margin": 0.75, "target_prov_hrs": 48, "sla_uptime_pct": 99.5},
    {"plan_id": "PLN-103", "plan_name": "Gigabit Pro", "segment": "Consumer", "arpu_usd": 89.0, "gross_margin": 0.78, "target_prov_hrs": 48, "sla_uptime_pct": 99.7},
    {"plan_id": "PLN-201", "plan_name": "SME Dedicated", "segment": "SME", "arpu_usd": 179.0, "gross_margin": 0.81, "target_prov_hrs": 72, "sla_uptime_pct": 99.9},
    {"plan_id": "PLN-301", "plan_name": "Enterprise DIA", "segment": "Enterprise", "arpu_usd": 499.0, "gross_margin": 0.84, "target_prov_hrs": 72, "sla_uptime_pct": 99.95},
]

CIRCLES = [
    "Metro North",
    "Metro South",
    "West Coast",
    "Central Hub",
    "East Corridor",
    "South Fiber",
]

# Cost & Business Case Assumptions (USD)
TICKET_HANDLING_COST_USD = 14.50
PROVISIONING_DELAY_THRESHOLD_HRS = 72.0

# Proposed Systems Solutions Investment Estimates (1-Time Implementation + Annual Maintenance)
SOLUTION_INVESTMENTS = {
    "billing_sync_fix": {"label": "Billing Trigger Sync (Order -> ONT_Provisioned)", "capex_usd": 85_000.0, "opex_annual_usd": 12_000.0},
    "crm_credit_lock_and_nodes": {"label": "CRM-Billing Credit Lock + Top-8 Node Upgrade", "capex_usd": 240_000.0, "opex_annual_usd": 28_000.0},
    "qlik_early_warning": {"label": "Qlik Repeat-Ticket Escalation & NOC Alerts", "capex_usd": 45_000.0, "opex_annual_usd": 10_000.0},
}

# Corporate Telecom & Qlik-Inspired Palette
PALETTE = {
    "navy": "#0F172A",
    "blue": "#1D4ED8",
    "qlik_green": "#009845",
    "teal": "#0D9488",
    "amber": "#D97706",
    "coral": "#E11D48",
    "slate": "#475569",
    "light_gray": "#F8FAFC",
    "border_gray": "#CBD5E1",
    "white": "#FFFFFF",
}
