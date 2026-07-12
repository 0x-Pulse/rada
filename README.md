# Rada — Courier Fleet Intelligence

**Rada** (Swahili: *radar*) is a courier operations platform for last-mile
delivery fleets: live order ingestion, per-workspace multi-tenancy,
courier performance tracking, GPS-integrity triage, and SMS/WhatsApp
alerting.

## What's real vs. what needs your own accounts

Everything in this repo is real, working code, verified end-to-end
(automated tests, not just "it compiles"). Two pieces genuinely can't be
completed further without things only an operator can provide:

| Capability | Status |
|---|---|
| Multi-tenant auth, per-workspace data isolation | **Fully working** — real signup/login, bcrypt-hashed passwords, tested |
| Live order ingestion (HTTP API) | **Fully working** — tested with real HTTP requests, not mocks |
| Courier leaderboard, integrity triage, zone efficiency, signals, map | **Fully working** |
| SMS/WhatsApp alerting | **Working integration code** — sending real messages requires *your own* Twilio account and phone number |
| Pricing / billing | **UI only** — no payment processor connected; needs *your own* Stripe (or similar) account |
| Real operator data | **Architecture ready** — still demonstrated on a relabeled public dataset; needs a real courier company's feed |

## Views

- **Signals** — auto-generated plain-language feed (on-time health, worst
  courier, integrity flag rate, slowest depot, volume trend). Can trigger
  a real SMS/WhatsApp alert for severe signals.
- **Overview** — fleet KPIs, daily volume, delivery-time and trip-distance
  distributions.
- **Courier Leaderboard** — ranked by on-time rate against a fixed SLA;
  drill into any courier's individual trend and flagged orders.
- **Integrity Triage** — ranked worklist of orders with an unusually long
  courier trip distance, for review before payout or dispute resolution.
- **Zone Efficiency** — per-depot median delivery time and trip distance.
- **Map** — sign-off point density, colored by integrity severity.
- **Pricing** / **Get Started** — public pages, no login required.

## Multi-tenancy & live ingestion

Each signup creates its own workspace (`tenant_id`). Data is scoped per
workspace two ways:

1. **CSV upload** — for a one-off look at your own export.
2. **Live ingestion API** — your order system POSTs orders as they happen:

```bash
curl -X POST https://your-deployment/api/v1/YOUR_TENANT_ID/orders \
  -H "X-API-Key: YOUR_API_KEY" -H "Content-Type: application/json" \
  -d '{"orders": [{"order_id": "o1", "courier_id": "c1", "city": "Dodoma",
  "depot_id": "d1", "receipt_time": "2026-07-12 08:00:00",
  "receipt_lat": -6.163, "receipt_lng": 35.752,
  "sign_time": "2026-07-12 08:31:00", "sign_lat": -6.161, "sign_lng": 35.749}]}'
```

The dashboard's "Live feed" data source reads directly from what's been
ingested for the signed-in workspace. See `pages/2_Get_Started.py` for the
full walkthrough.

## Canonical schema

Every module (metrics, integrity, insights, geo, ingestion) works against
a canonical schema (`core/schema.py`): `order_id, courier_id, city,
depot_id, receipt_time, receipt_lat, receipt_lng, sign_time, sign_lat,
sign_lng`. The original demo CSV is normalized into this schema at load
time. Pointing Rada at a real operator's export means writing one mapping
function in `schema.py` — nothing else changes.

## Why this exists

Earlier work on this dataset (`tcra_competition.ipynb`, TCRA hackathon,
2nd place) built a broad exploratory system: delivery-time prediction, a
six-method anomaly ensemble, and a wide monitoring dashboard — good for
demonstrating range under time pressure, not scoped to a specific decision
a specific user needs to make. Rada narrows that down on purpose:

- **Courier ranking** replaces the unvalidated anomaly ensemble with a
  transparent, explainable metric set (on-time rate against a fixed SLA,
  median delivery time, order volume).
- **GPS-integrity triage** replaces "detect anomalous delivery time" with
  a single, defensible rule: how does this order's courier trip distance
  (receipt point → sign-off point) compare to the rest of the fleet?

> **Build note kept, not smoothed over:** the original integrity design
> compared the sign-off point to the dataset's `poi_lat/poi_lng` field
> and flagged anything more than ~1km away. Testing against the real data
> showed `poi` is routinely hundreds of km from receipt/sign coordinates
> for the same order — not a plausible last-mile trip. The signal was
> rebuilt around receipt→sign trip distance with fleet-relative
> percentile flagging instead. `poi` is excluded from the Map view for
> the same reason.

## Data disclosure

The demo dataset (`delivery_five_cities_tanzania.csv`) uses a schema —
`aoi_id`, `from_dipan_id`, hashed `typecode`, evenly split city volumes —
consistent with a public last-mile logistics research dataset, re-labeled
with Tanzanian city names for this project. **Rada's methodology is
validated against this dataset as a proof of concept; live workspace data
via the ingestion API is real, but the bundled demo dataset is not.**

## Build log

Built and committed in stages, including documented mid-build fixes
rather than a rewritten clean history — the two most notable:

- Pivoted the integrity signal after discovering `poi` decorrelation
  (see above)
- Fixed `ingest_orders` using `to_sql` append, which violated the
  `order_id` PRIMARY KEY on re-sent orders — caught by an idempotency
  test, not by the earlier manual curl smoke test

Full history: canonical schema refactor → live ingestion API → auth &
multi-tenancy → alerting → light theme redesign → pricing/onboarding
pages → Docker (two services) → CI.

## Stack

Python, pandas, Streamlit (dashboard), FastAPI (ingestion API), Plotly,
SQLite (per-tenant storage), streamlit-authenticator (auth), Twilio
(alerting, optional). No ML model training — every number on screen is a
metric or a percentile, explainable under questioning.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1: dashboard
streamlit run app.py

# Terminal 2: ingestion API
uvicorn ingest_api:app --port 8000
```

## Run with Docker

```bash
docker compose up --build
```
Starts both services: dashboard on `:8501`, ingestion API on `:8000`.
Set `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`, and
`RADA_API_KEYS` as environment variables (or a `.env` file) before
`docker compose up` to enable real alerting and secure ingestion.

## Run tests

```bash
pytest tests/ -v
```
38 tests: unit tests on synthetic fixtures, a real-data integration test,
auth/tenancy tests, ingestion storage tests, and FastAPI `TestClient`
tests against the actual HTTP endpoints (not mocked).

## Deploy

`.github/workflows/ci.yml` runs the full test suite, a compile check, and
a Docker build on every push. For a live public link to the dashboard,
[Streamlit Community Cloud](https://streamlit.io/cloud) is the fastest
path (point it at `app.py`) — though note the ingestion API needs its own
host (Community Cloud only runs the Streamlit process), so live-feed
ingestion won't work on that path without deploying `ingest_api.py`
separately (e.g. Docker on any container host, Railway, Fly.io, etc.).

## Author

Suleiman Adam Machano (0x-Pulse)
