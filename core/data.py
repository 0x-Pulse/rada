"""
core/data.py

Cleaning and feature enrichment, working against the canonical schema
(core/schema.py) rather than any one dataset's raw column names. Any data
source -- the original CSV, a live API feed, a future real operator export
-- gets normalized to canonical columns first, then passed through
`clean_and_enrich` here.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from core.schema import CANONICAL_COLUMNS, normalize_legacy_csv, validate_canonical

EARTH_RADIUS_KM = 6371.0


def _haversine_km(lat1, lng1, lat2, lng2) -> pd.Series:
    """Vectorized great-circle distance in kilometers."""
    lat1, lng1, lat2, lng2 = map(np.radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlng / 2.0) ** 2
    c = 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    return EARTH_RADIUS_KM * c


def _parse_timestamp(series: pd.Series, assumed_year: int = 2023) -> pd.Series:
    """Handle both real ISO timestamps and the source dataset's
    'MM-DD HH:MM:SS' (year-less) format."""
    s = series.astype(str)
    needs_year = s.str.match(r"^\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", na=False)
    s.loc[needs_year] = f"{assumed_year}-" + s.loc[needs_year]
    return pd.to_datetime(s, errors="coerce")


def clean_and_enrich(df: pd.DataFrame) -> pd.DataFrame:
    """Takes a canonical-schema dataframe and adds derived fields:
      - receipt_time, sign_time as real datetimes
      - delivery_time_minutes: sign_time - receipt_time
      - trip_distance_km: receipt point -> sign-off point
      - receipt_hour, receipt_dow, receipt_date
    """
    validate_canonical(df)
    df = df.copy()

    df["receipt_time"] = _parse_timestamp(df["receipt_time"])
    df["sign_time"] = _parse_timestamp(df["sign_time"])
    df = df.dropna(subset=["receipt_time", "sign_time"]).copy()

    df["delivery_time_minutes"] = (
        df["sign_time"] - df["receipt_time"]
    ).dt.total_seconds() / 60.0
    df = df[(df["delivery_time_minutes"] > 0) & (df["delivery_time_minutes"] < 60 * 24 * 3)]

    df["trip_distance_km"] = _haversine_km(
        df["receipt_lat"], df["receipt_lng"], df["sign_lat"], df["sign_lng"]
    )

    df["receipt_hour"] = df["receipt_time"].dt.hour
    df["receipt_dow"] = df["receipt_time"].dt.day_name()
    df["receipt_date"] = df["receipt_time"].dt.date

    return df.reset_index(drop=True)


def load_legacy_csv(path_or_buffer) -> pd.DataFrame:
    """Load the original TCRA-hackathon-derived CSV, normalize to
    canonical schema, and clean/enrich. This is the path used for the
    demo dataset; a real operator would instead use load_canonical_df
    with data already in canonical form (e.g. from the ingestion API)."""
    raw = pd.read_csv(path_or_buffer)
    canonical = normalize_legacy_csv(raw)
    return clean_and_enrich(canonical)


def load_canonical_df(df: pd.DataFrame) -> pd.DataFrame:
    """Clean/enrich a dataframe that's already in canonical form (e.g.
    pulled from the live ingestion API)."""
    return clean_and_enrich(df)


# Backwards-compatible alias -- earlier version of this module exposed
# load_and_clean() directly against the legacy CSV schema.
load_and_clean = load_legacy_csv
