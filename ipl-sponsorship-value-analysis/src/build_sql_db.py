"""Build SQLite database (sql/ipl_sponsorship.db) from raw CSVs and verify analytical SQL queries."""

from __future__ import annotations

import sqlite3
import pandas as pd

from src.config import DATA_RAW_DIR, SQL_DIR


def main() -> None:
    db_path = SQL_DIR / "ipl_sponsorship.db"
    schema_sql = (SQL_DIR / "01_schema_and_views.sql").read_text(encoding="utf-8")
    kpi_sql = (SQL_DIR / "02_nielsen_kpi_queries.sql").read_text(encoding="utf-8")

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_sql)

        table_files = [
            ("franchises", "franchises.csv"),
            ("asset_tiers", "asset_tiers.csv"),
            ("sponsors", "sponsors.csv"),
            ("matches", "matches.csv"),
            ("exposure_logs", "exposure_logs.csv"),
            ("fan_brand_survey", "fan_brand_survey.csv"),
        ]
        for table_name, filename in table_files:
            df = pd.read_csv(DATA_RAW_DIR / filename)
            df.to_sql(table_name, conn, if_exists="append", index=False)

        conn.commit()
        print(f"Built SQLite database at {db_path}")

        # Execute and print summary check of analytical queries
        statements = [s.strip() for s in kpi_sql.split(";") if s.strip() and not s.strip().startswith("--") or "SELECT" in s.upper()]
        for idx, stmt in enumerate(statements, start=1):
            # strip leading comment lines for readability
            lines = [ln for ln in stmt.splitlines() if not ln.strip().startswith("--")]
            clean_stmt = "\n".join(lines).strip()
            if not clean_stmt:
                continue
            res = pd.read_sql_query(clean_stmt, conn)
            print(f"\n--- SQL Query {idx} ({len(res)} rows) ---")
            print(res.to_string(index=False))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
