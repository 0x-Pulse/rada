# Rada — Courier Fleet Intelligence

**Rada** (Swahili: *radar*) is a courier operations tool built for last-mile
delivery fleets. It answers questions an ops manager asks every day:

1. **What needs my attention right now?** (Signals — plain-language, auto-generated)
2. **Which couriers and routes are underperforming?** (Leaderboard + drill-down)
3. **Which completed deliveries look suspicious?** (Integrity Triage)
4. **Where is this happening geographically?** (Map)

It is not a general-purpose "delivery intelligence" dashboard. Every view
maps to a decision a dispatcher can act on the same day.

## Views

- **Signals** — an auto-generated plain-language feed (on-time health, worst
  courier, integrity flag rate, slowest depot, volume trend). Every sentence
  traces back to a number computed elsewhere in the app — nothing is
  predicted or inferred.
- **Overview** — fleet KPIs, daily volume, delivery-time and trip-distance
  distributions.
- **Courier Leaderboard** — ranked by on-time rate against a fixed SLA;
  select any courier to see their individual daily trend and their specific
  flagged orders.
- **Integrity Triage** — a ranked worklist of orders with an unusually long
  courier trip distance, for review before payout or dispute resolution.
- **Zone Efficiency** — per-depot median delivery time and trip distance.
- **Map** — sign-off point density, colored by integrity severity.

All views respect global sidebar filters: date range, city, SLA, and the
integrity flag percentile.

## Why this exists

Earlier work on this dataset (`tcra_competition.ipynb`, TCRA hackathon,
2nd place) built a broad exploratory system: delivery-time prediction, a
six-method anomaly ensemble, and a wide monitoring dashboard — good for
demonstrating range under time pressure, not scoped to a specific decision
a specific user needs to make. Rada narrows that down on purpose:

- **Courier ranking** replaces the unvalidated anomaly ensemble with a
  transparent, explainable metric set (on-time rate against a fixed SLA,
  median delivery time, order volume) — grounded in `delivery_user_id`
  rather than a self-referential quantile threshold.
- **GPS-integrity triage** replaces "detect anomalous delivery time" with
  a single, defensible rule: how does this order's courier trip distance
  (receipt point → sign-off point) compare to the rest of the fleet? That's
  a direct proxy for disputed or fraudulent delivery confirmations — a real
  line item, not an abstract anomaly score.

> **Build note:** the original design compared the sign-off point to the
> dataset's `poi_lat/poi_lng` field (assumed to be the labeled delivery
> address) and flagged anything more than ~1km away. Smoke-testing against
> the real data showed `poi` is routinely hundreds of km from the
> receipt/sign coordinates for the same order — not a plausible last-mile
> trip, and not usable as ground truth. That's documented in the
> `core/integrity.py` module rather than quietly fixed and hidden: the
> signal now compares each order's receipt→sign trip distance to the
> fleet's own distribution (percentile-based), which is a weaker but
> honest claim — "unusual for this fleet," not "GPS-verified fraud."
> `poi` is excluded from the Map view for the same reason.

## Data disclosure

The dataset (`delivery_five_cities_tanzania.csv`) uses a schema — `aoi_id`,
`from_dipan_id`, hashed `typecode`, evenly split city volumes — consistent
with a public last-mile logistics research dataset, re-labeled with
Tanzanian city names for this project. This is disclosed here and inside
the app itself. **Rada's methodology is validated against this dataset as
a proof of concept; it is designed to be pointed at a real operator's live
data, not presented as already-proven on live Tanzanian courier data.**

## Build log

This repo is built and committed in stages so the history reflects real
incremental work, including a documented mid-build fix (see the "pivot
integrity signal" commit) rather than a rewritten clean history:

1. Project scaffold + README + data disclosure
2. Data loading & cleaning core
3. Courier & zone performance metrics
4. GPS-integrity triage (first version)
5. Design system v1
6. **Fix**: pivoted integrity signal after discovering `poi` decorrelation
7. Config fix
8. Design system v2 — duotone glass-console visual identity
9. Insights module (plain-language signals), with a caught-and-fixed
   dataset-boundary artifact in the volume-trend signal
10. Geo module for the Map view
11. Global filters, courier drill-down, Signals tab, Map tab
12. Pytest suite (synthetic fixtures + real-data integration test)
13. Dockerfile, docker-compose, healthcheck
14. GitHub Actions CI

## Stack

Python, pandas, Streamlit, Plotly. No model training in v1 — this is a
metrics-and-rules tool by design, which keeps every number on screen
explainable under questioning.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run with Docker

```bash
docker compose up --build
```
Then open http://localhost:8501. Drop your CSV into `data/` (mounted
read-only into the container) or upload it directly in the app sidebar.

## Run tests

```bash
pytest tests/ -v
```

## Deploy

The included GitHub Actions workflow (`.github/workflows/ci.yml`) runs
tests and a Docker build on every push. For a live public link, the
fastest path is [Streamlit Community Cloud](https://streamlit.io/cloud) —
point it at this repo and `app.py`; for a private/production deployment,
build the Docker image and run it behind your own reverse proxy or on any
container host.

## Author

Suleiman Adam Machano (0x-Pulse)

