"""
core/ingestion.py

Storage layer for live order ingestion. Each tenant (workspace) gets its
own SQLite file under data/tenants/<tenant_id>.db -- simple, file-based,
zero external infra to run, and trivially swappable for Postgres later
(the interface here is small on purpose).

This is the piece that turns Rada from "upload a CSV" into "point your
order system at this endpoint and the dashboard updates automatically."
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from core.schema import CANONICAL_COLUMNS, validate_canonical

TENANT_DB_DIR = Path("data/tenants")

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    courier_id TEXT NOT NULL,
    city TEXT,
    depot_id TEXT,
    receipt_time TEXT NOT NULL,
    receipt_lat REAL NOT NULL,
    receipt_lng REAL NOT NULL,
    sign_time TEXT NOT NULL,
    sign_lat REAL NOT NULL,
    sign_lng REAL NOT NULL,
    ingested_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def _db_path(tenant_id: str) -> Path:
    TENANT_DB_DIR.mkdir(parents=True, exist_ok=True)
    safe_id = "".join(c for c in tenant_id if c.isalnum() or c in ("-", "_"))
    if not safe_id:
        raise ValueError("Invalid tenant_id")
    return TENANT_DB_DIR / f"{safe_id}.db"


def init_tenant_db(tenant_id: str) -> None:
    with sqlite3.connect(_db_path(tenant_id)) as conn:
        conn.execute(_CREATE_TABLE_SQL)


def ingest_orders(tenant_id: str, orders: list[dict]) -> dict:
    """Insert or update a batch of canonical-schema order records for a
    tenant. Re-sending an order_id that already exists replaces it (e.g.
    an order whose sign_time gets updated once actually delivered).
    Raises ValueError on schema mismatch before touching the database, so
    a bad payload fails fast and clean."""
    if not orders:
        return {"received": 0, "inserted": 0}

    df = pd.DataFrame(orders)
    validate_canonical(df)
    df = df[CANONICAL_COLUMNS]

    init_tenant_db(tenant_id)
    placeholders = ", ".join(["?"] * len(CANONICAL_COLUMNS))
    columns = ", ".join(CANONICAL_COLUMNS)
    sql = f"INSERT OR REPLACE INTO orders ({columns}) VALUES ({placeholders})"

    rows = [tuple(r) for r in df[CANONICAL_COLUMNS].itertuples(index=False, name=None)]
    with sqlite3.connect(_db_path(tenant_id)) as conn:
        conn.executemany(sql, rows)
        conn.commit()

    return {"received": len(orders), "inserted": len(df)}


def read_tenant_orders(tenant_id: str) -> pd.DataFrame:
    """Read all ingested orders for a tenant as a canonical-schema
    dataframe. Returns an empty (but correctly-shaped) dataframe if the
    tenant has no data yet."""
    path = _db_path(tenant_id)
    if not path.exists():
        return pd.DataFrame(columns=CANONICAL_COLUMNS)
    with sqlite3.connect(path) as conn:
        df = pd.read_sql("SELECT * FROM orders", conn)
    if df.empty:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)
    return df[CANONICAL_COLUMNS]


def tenant_order_count(tenant_id: str) -> int:
    path = _db_path(tenant_id)
    if not path.exists():
        return 0
    with sqlite3.connect(path) as conn:
        cur = conn.execute("SELECT COUNT(*) FROM orders")
        return cur.fetchone()[0]
