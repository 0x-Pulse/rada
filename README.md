# Rada — Courier Fleet Intelligence

**Rada** (Swahili: *radar*) is a courier operations tool built for last-mile
delivery fleets. It answers two questions an ops manager asks every morning:

1. **Which couriers and routes are underperforming right now?**
2. **Which completed deliveries look suspicious and need a second look before
   payout or dispute resolution?**

It is not a general-purpose "delivery intelligence" dashboard. It is scoped
to two things a dispatcher can act on today: a courier/zone performance
leaderboard, and a GPS-integrity triage queue.

## Why this exists

Earlier work on this dataset (`tcra_competition.ipynb`, submitted for the
TCRA hackathon, 2nd place) built a broad exploratory system: delivery-time
prediction, a six-method anomaly ensemble, and a wide monitoring dashboard.
It was good for demonstrating range under time pressure. It was not scoped
to a specific decision a specific user needs to make.

Rada narrows that down on purpose:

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
incremental work:

1. Project scaffold + README + data disclosure
2. Data loading & cleaning core (`core/data.py`)
3. Courier & zone performance metrics (`core/metrics.py`)
4. GPS-integrity triage logic (`core/integrity.py`)
5. Streamlit UI shell + design system (`app.py`, `.streamlit/`)
6. Wired dashboard: Overview, Courier Leaderboard, Integrity Triage, Zones
7. Polish, empty/error states, README finalization

## Stack

Python, pandas, Streamlit, Plotly. No model training required for v1 — this
is a metrics-and-rules tool by design, which keeps every number on screen
explainable under questioning.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Author

Suleiman Adam Machano (0x-Pulse)
