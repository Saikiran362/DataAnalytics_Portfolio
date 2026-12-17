"""Build SQLite warehouse (sql/telecom_ops.db) and execute all 8 complex RCA queries."""

from __future__ import annotations

from pathlib import Path
import sqlite3
import pandas as pd

from src.config import DATA_PROCESSED_DIR, DATA_RAW_DIR, SQL_DIR


def build_sqlite_warehouse() -> Path:
    SQL_DIR.mkdir(parents=True, exist_ok=True)
    db_path = SQL_DIR / "telecom_ops.db"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        # Raw tables (for SQL-native staging views)
        for tbl, fname in [
            ("raw_subscribers", "subscribers_raw.csv"),
            ("raw_network_incidents", "network_incidents_raw.csv"),
            ("raw_support_tickets", "support_tickets_raw.csv"),
            ("raw_billing_ledger", "billing_ledger_raw.csv"),
        ]:
            pd.read_csv(DATA_RAW_DIR / fname, low_memory=False).to_sql(tbl, conn, if_exists="replace", index=False)

        # Clean tables & mart
        for tbl, fname in [
            ("dim_plans", "dim_plans.csv"),
            ("dim_nodes", "dim_nodes.csv"),
            ("subscribers", "subscribers_clean.csv"),
            ("network_incidents", "network_incidents_clean.csv"),
            ("support_tickets", "support_tickets_clean.csv"),
            ("billing_ledger", "billing_ledger_clean.csv"),
            ("subscriber_ops_mart", "subscriber_ops_mart.csv"),
            ("data_quality_audit", "data_quality_audit.csv"),
        ]:
            pd.read_csv(DATA_PROCESSED_DIR / fname, low_memory=False).to_sql(tbl, conn, if_exists="replace", index=False)

        conn.executescript(
            """
            CREATE INDEX idx_subs_id ON subscribers(subscriber_id);
            CREATE INDEX idx_subs_node ON subscribers(node_id);
            CREATE INDEX idx_inc_node ON network_incidents(node_id);
            CREATE INDEX idx_tkt_sub ON support_tickets(subscriber_id);
            CREATE INDEX idx_bill_sub_m ON billing_ledger(subscriber_id, billing_month);
            CREATE INDEX idx_mart_sub ON subscriber_ops_mart(subscriber_id);
            """
        )

        # Execute SQL cleaning views and reconcile row counts vs Python
        schema_sql = (SQL_DIR / "01_schema_and_cleaning.sql").read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        for v_tbl, c_tbl in [
            ("v_subscribers_clean", "subscribers"),
            ("v_incidents_clean", "network_incidents"),
            ("v_tickets_clean", "support_tickets"),
            ("v_billing_clean", "billing_ledger"),
        ]:
            sql_n = conn.execute(f"SELECT COUNT(*) FROM {v_tbl}").fetchone()[0]
            py_n = conn.execute(f"SELECT COUNT(*) FROM {c_tbl}").fetchone()[0]
            print(f"Reconciled {c_tbl}: SQL view={sql_n:,} vs Python={py_n:,}")

        # Execute and validate all 8 complex RCA queries
        rca_sql = (SQL_DIR / "02_telecom_rca_queries.sql").read_text(encoding="utf-8")
        queries = [q.strip() for q in rca_sql.split(";") if q.strip()]
        for idx, q in enumerate(queries, 1):
            df_q = pd.read_sql_query(q, conn)
            print(f"  Query Q{idx}: {len(df_q)} rows x {len(df_q.columns)} cols OK")
    finally:
        conn.close()
    return db_path


if __name__ == "__main__":
    build_sqlite_warehouse()
