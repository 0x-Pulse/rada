"""
ingest_api.py

Live ingestion API. A real courier company's order system POSTs new/updated
orders here as they happen; the Streamlit app reads them back per-workspace.
This is what makes Rada a live system rather than a CSV-upload demo.

Run alongside the Streamlit app (see docker-compose.yml):
    uvicorn ingest_api:app --host 0.0.0.0 --port 8000

Auth: a per-tenant API key, set via environment variable at deploy time
(RADA_API_KEYS="tenant_a:key123,tenant_b:key456"). This is intentionally
simple (no OAuth, no token expiry) -- appropriate for a service-to-service
webhook, not for end-user login (see core/auth.py for that, used by the
Streamlit app itself).
"""

from __future__ import annotations

import os
from typing import List

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from core.ingestion import ingest_orders, tenant_order_count

app = FastAPI(
    title="Rada Ingestion API",
    description="Live order ingestion for Rada courier fleet intelligence.",
    version="1.0.0",
)


def _load_api_keys() -> dict[str, str]:
    """tenant_id -> api_key, from RADA_API_KEYS env var.
    Format: 'tenant_a:key123,tenant_b:key456'
    If unset, falls back to a single demo tenant with a demo key -- fine
    for local testing, NOT fine for a real deployment. Set RADA_API_KEYS
    before deploying for real."""
    raw = os.environ.get("RADA_API_KEYS", "demo:demo-key-change-me")
    pairs = [p.split(":", 1) for p in raw.split(",") if ":" in p]
    return {tenant: key for tenant, key in pairs}


class OrderIn(BaseModel):
    order_id: str
    courier_id: str
    city: str = ""
    depot_id: str = ""
    receipt_time: str
    receipt_lat: float
    receipt_lng: float
    sign_time: str
    sign_lat: float
    sign_lng: float


class IngestPayload(BaseModel):
    orders: List[OrderIn] = Field(..., min_length=1, max_length=5000)


def _authenticate(tenant_id: str, x_api_key: str | None) -> None:
    keys = _load_api_keys()
    expected = keys.get(tenant_id)
    if expected is None:
        raise HTTPException(status_code=404, detail="Unknown tenant")
    if x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/{tenant_id}/orders")
def post_orders(tenant_id: str, payload: IngestPayload, x_api_key: str | None = Header(default=None)):
    """Accepts a batch of orders in canonical schema and stores them for
    the given tenant. Idempotent on order_id -- re-sending the same order
    (e.g. an updated sign_time once delivered) replaces the prior record."""
    _authenticate(tenant_id, x_api_key)
    orders = [o.model_dump() for o in payload.orders]
    result = ingest_orders(tenant_id, orders)
    return {"tenant_id": tenant_id, **result}


@app.get("/api/v1/{tenant_id}/orders/count")
def get_order_count(tenant_id: str, x_api_key: str | None = Header(default=None)):
    _authenticate(tenant_id, x_api_key)
    return {"tenant_id": tenant_id, "order_count": tenant_order_count(tenant_id)}
