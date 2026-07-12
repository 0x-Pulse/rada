import shutil
from pathlib import Path

import pytest

from core.ingestion import ingest_orders, read_tenant_orders, tenant_order_count, TENANT_DB_DIR

TEST_TENANT = "pytest_tenant"

SAMPLE_ORDER = {
    "order_id": "t1",
    "courier_id": "c1",
    "city": "Dodoma",
    "depot_id": "d1",
    "receipt_time": "2026-01-01 08:00:00",
    "receipt_lat": -6.16,
    "receipt_lng": 35.74,
    "sign_time": "2026-01-01 08:30:00",
    "sign_lat": -6.161,
    "sign_lng": 35.741,
}


@pytest.fixture(autouse=True)
def _cleanup_tenant_db():
    yield
    db_file = TENANT_DB_DIR / f"{TEST_TENANT}.db"
    if db_file.exists():
        db_file.unlink()


def test_ingest_and_read_roundtrip():
    result = ingest_orders(TEST_TENANT, [SAMPLE_ORDER])
    assert result == {"received": 1, "inserted": 1}

    df = read_tenant_orders(TEST_TENANT)
    assert len(df) == 1
    assert df.iloc[0]["order_id"] == "t1"


def test_ingest_is_idempotent_on_order_id():
    ingest_orders(TEST_TENANT, [SAMPLE_ORDER])
    updated = dict(SAMPLE_ORDER, sign_time="2026-01-01 09:00:00")
    ingest_orders(TEST_TENANT, [updated])

    df = read_tenant_orders(TEST_TENANT)
    assert len(df) == 1  # same order_id, not duplicated
    assert "09:00:00" in df.iloc[0]["sign_time"]


def test_ingest_rejects_missing_columns():
    bad_order = {"order_id": "t2", "courier_id": "c1"}
    with pytest.raises(ValueError):
        ingest_orders(TEST_TENANT, [bad_order])


def test_tenant_order_count_reflects_inserts():
    assert tenant_order_count(TEST_TENANT) == 0
    ingest_orders(TEST_TENANT, [SAMPLE_ORDER])
    assert tenant_order_count(TEST_TENANT) == 1


def test_read_empty_tenant_returns_correct_shape():
    df = read_tenant_orders("nonexistent_tenant_xyz")
    assert df.empty
    from core.schema import CANONICAL_COLUMNS
    assert list(df.columns) == CANONICAL_COLUMNS
