"""
core/schema.py

Canonical order schema. Everything downstream (metrics, integrity, insights,
geo, the live ingestion API) works against these column names, not against
the original dataset's field names (`from_dipan_id`, `poi_lng`, etc.), which
are specific to the public research dataset this project started from.

Any real operator's export or API feed gets mapped to this schema once,
here, at the boundary. That's the difference between "a tool that works on
this CSV" and "a tool that works on any courier company's data."

Canonical columns
------------------
order_id      : str  -- unique order identifier
courier_id    : str  -- who delivered it
city          : str  -- city/region label
depot_id      : str  -- dispatch point / depot / hub identifier
receipt_time  : str  -- ISO 8601 or 'MM-DD HH:MM:SS' (assumed-year handled)
receipt_lat   : float
receipt_lng   : float
sign_time     : str
sign_lat      : float
sign_lng      : float
"""

from __future__ import annotations

import pandas as pd

CANONICAL_COLUMNS = [
    "order_id",
    "courier_id",
    "city",
    "depot_id",
    "receipt_time",
    "receipt_lat",
    "receipt_lng",
    "sign_time",
    "sign_lat",
    "sign_lng",
]

# Maps this project's original dataset (public research dataset,
# city-relabeled for Tanzania -- see README) into the canonical schema.
LEGACY_TCRA_DATASET_MAP = {
    "order_id": "order_id",
    "delivery_user_id": "courier_id",
    "from_city_name": "city",
    "from_dipan_id": "depot_id",
    "receipt_time": "receipt_time",
    "receipt_lat": "receipt_lat",
    "receipt_lng": "receipt_lng",
    "sign_time": "sign_time",
    "sign_lat": "sign_lat",
    "sign_lng": "sign_lng",
    # poi_lat/poi_lng intentionally dropped -- see core/integrity.py
    # docstring for why they're not carried forward.
}


def normalize_legacy_csv(df: pd.DataFrame) -> pd.DataFrame:
    """Map the original TCRA-hackathon dataset's columns to the canonical
    schema. Raises if any required source column is missing."""
    missing = [c for c in LEGACY_TCRA_DATASET_MAP if c not in df.columns]
    if missing:
        raise ValueError(f"Legacy dataset is missing expected columns: {missing}")
    out = df[list(LEGACY_TCRA_DATASET_MAP.keys())].rename(columns=LEGACY_TCRA_DATASET_MAP)
    return out[CANONICAL_COLUMNS]


def validate_canonical(df: pd.DataFrame) -> None:
    """Raise a clear error if a dataframe doesn't match the canonical
    schema -- used at the ingestion API boundary so a bad payload fails
    fast with a readable message instead of breaking a metric three
    modules downstream."""
    missing = [c for c in CANONICAL_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Data is missing required canonical columns: {missing}")
