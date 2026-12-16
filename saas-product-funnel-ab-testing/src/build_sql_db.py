"""Load raw and clean tables into SQLite (sql/saas_growth.db) and verify SQL views & KPIs."""

from __future__ import annotations

from pathlib import Path
import sqlite3
import pandas as pd

from src.config import DATA_PROCESSED_DIR, DATA_RAW_DIR, SQL_DIR


def build_sqlite_database() -> Path:
    db_path = SQL_DIR / "saas_growth.db"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        # Load raw tables (to support SQL-native staging views)
        for tbl, fname in [
            ("raw_users", "users_raw.csv"),
            ("raw_events", "events_raw.csv"),
            ("raw_experiments", "experiments_raw.csv"),
            ("raw_subscriptions", "subscriptions_raw.csv"),
        ]:
            df = pd.read_csv(DATA_RAW_DIR / fname)
            df.to_sql(tbl, conn, if_exists="replace", index=False)

        # Load clean warehouse tables & mart
        for tbl, fname in [
            ("users", "users_clean.csv"),
            ("events", "events_clean.csv"),
            ("experiments", "experiments_clean.csv"),
            ("subscriptions", "subscriptions_clean.csv"),
            ("user_funnel_mart", "user_funnel_mart.csv"),
            ("data_quality_audit", "data_quality_audit.csv"),
        ]:
            df = pd.read_csv(DATA_PROCESSED_DIR / fname, low_memory=False)
            df.to_sql(tbl, conn, if_exists="replace", index=False)

        # Indexes for analytical query speed
        conn.executescript(
            """
            CREATE INDEX idx_users_id ON users(user_id);
            CREATE INDEX idx_events_uid_name ON events(user_id, event_name);
            CREATE INDEX idx_mart_uid ON user_funnel_mart(user_id);
            CREATE INDEX idx_mart_exp ON user_funnel_mart(experiment_id, variant, device_type);
            CREATE INDEX idx_mart_ch ON user_funnel_mart(acquisition_channel, signup_month);
            """
        )

        # Execute schema & cleaning views SQL
        schema_sql = (SQL_DIR / "01_schema_and_cleaning.sql").read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        # Reconcile SQL staging view row count vs Python clean users
        sql_clean_users = conn.execute("SELECT COUNT(*) FROM v_users_clean").fetchone()[0]
        py_clean_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        sql_clean_events = conn.execute("SELECT COUNT(*) FROM v_events_clean").fetchone()[0]
        py_clean_events = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]

        print(
            f"SQLite DB built at {db_path} | "
            f"Users (SQL vs Py): {sql_clean_users:,} vs {py_clean_users:,} | "
            f"Events (SQL vs Py): {sql_clean_events:,} vs {py_clean_events:,}"
        )

        # Validate Q1 funnel query from 02_product_analytics_queries.sql
        q_sql = (SQL_DIR / "02_product_analytics_queries.sql").read_text(encoding="utf-8")
        first_query = q_sql.split(";")[0]
        df_q1 = pd.read_sql_query(first_query, conn)
        print("\nSQL Funnel Check (Q1):")
        print(df_q1.to_string(index=False))
    finally:
        conn.close()
    return db_path


if __name__ == "__main__":
    from pathlib import Path
    build_sqlite_database()
