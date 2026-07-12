import os

import pytest
from fastapi.testclient import TestClient

from core.ingestion import TENANT_DB_DIR

TEST_TENANT = "pytest_api_tenant"
TEST_KEY = "pytest-key-123"


@pytest.fixture(autouse=True)
def _env_and_cleanup(monkeypatch):
    monkeypatch.setenv("RADA_API_KEYS", f"{TEST_TENANT}:{TEST_KEY}")
    yield
    db_file = TENANT_DB_DIR / f"{TEST_TENANT}.db"
    if db_file.exists():
        db_file.unlink()


@pytest.fixture
def client():
    # Import after env var is set so _load_api_keys() picks it up fresh
    import importlib
    import ingest_api
    importlib.reload(ingest_api)
    return TestClient(ingest_api.app)


SAMPLE_PAYLOAD = {
    "orders": [{
        "order_id": "api1",
        "courier_id": "c1",
        "city": "Dodoma",
        "depot_id": "d1",
        "receipt_time": "2026-01-01 08:00:00",
        "receipt_lat": -6.16,
        "receipt_lng": 35.74,
        "sign_time": "2026-01-01 08:30:00",
        "sign_lat": -6.161,
        "sign_lng": 35.741,
    }]
}


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_post_orders_with_valid_key_succeeds(client):
    resp = client.post(
        f"/api/v1/{TEST_TENANT}/orders",
        json=SAMPLE_PAYLOAD,
        headers={"X-API-Key": TEST_KEY},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["received"] == 1
    assert body["inserted"] == 1


def test_post_orders_with_wrong_key_returns_401(client):
    resp = client.post(
        f"/api/v1/{TEST_TENANT}/orders",
        json=SAMPLE_PAYLOAD,
        headers={"X-API-Key": "wrong-key"},
    )
    assert resp.status_code == 401


def test_post_orders_unknown_tenant_returns_404(client):
    resp = client.post(
        "/api/v1/nonexistent_tenant/orders",
        json=SAMPLE_PAYLOAD,
        headers={"X-API-Key": "anything"},
    )
    assert resp.status_code == 404


def test_post_orders_empty_list_returns_422(client):
    resp = client.post(
        f"/api/v1/{TEST_TENANT}/orders",
        json={"orders": []},
        headers={"X-API-Key": TEST_KEY},
    )
    assert resp.status_code == 422  # pydantic min_length=1 validation


def test_count_endpoint_reflects_ingested_orders(client):
    client.post(f"/api/v1/{TEST_TENANT}/orders", json=SAMPLE_PAYLOAD, headers={"X-API-Key": TEST_KEY})
    resp = client.get(f"/api/v1/{TEST_TENANT}/orders/count", headers={"X-API-Key": TEST_KEY})
    assert resp.status_code == 200
    assert resp.json()["order_count"] == 1
