"""
core/data.py

Loading and cleaning for the Rada courier dataset.

Design note: kept deliberately simple and explainable. No feature
engineering that can't be explained in one sentence — every downstream
metric traces back to a column a dispatcher would recognize.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "order_id",
    "from_dipan_id",
    "from_city_name",
    "delivery_user_id",
    "poi_lng",
    "poi_lat",
    "receipt_time",
    "receipt_lng",
    "receipt_lat",
    "sign_time",
    "sign_lng",
    "sign_lat",
]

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
    """Handle 'MM-DD HH:MM:SS' timestamps missing a year, as found in the
    source dataset. Assumes a single-year window, which is true for this
    dataset; flagged here explicitly so it's not silently baked in."""
    s = series.astype(str)
    needs_year = s.str.match(r"^\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", na=False)
    s.loc[needs_year] = f"{assumed_year}-" + s.loc[needs_year]
    return pd.to_datetime(s, errors="coerce")


def load_and_clean(path_or_buffer) -> pd.DataFrame:
    """Load the raw CSV and return a cleaned, feature-enriched dataframe.

    Adds:
      - receipt_time, sign_time as real datetimes
      - delivery_time_minutes: sign_time - receipt_time
      - trip_distance_km: receipt point -> sign-off point, the courier's
        actual traveled distance (see note below on why poi is not used)
    """
    df = pd.read_csv(path_or_buffer)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")

    df["receipt_time"] = _parse_timestamp(df["receipt_time"])
    df["sign_time"] = _parse_timestamp(df["sign_time"])

    df = df.dropna(subset=["receipt_time", "sign_time"]).copy()

    df["delivery_time_minutes"] = (
        df["sign_time"] - df["receipt_time"]
    ).dt.total_seconds() / 60.0

    # Drop physically impossible rows: negative or absurdly long durations
    df = df[(df["delivery_time_minutes"] > 0) & (df["delivery_time_minutes"] < 60 * 24 * 3)]

    # NOTE: poi_lat/poi_lng were originally intended as the delivery point,
    # with the idea of measuring courier GPS deviation against it. Data
    # inspection showed poi coordinates are decorrelated from receipt/sign
    # coordinates for the same order (routinely hundreds of km apart, which
    # is not a plausible last-mile trip) — so poi is not usable as a
    # per-order ground-truth destination in this dataset. Retained in the
    # frame for reference but not used in any metric below.
    #
    # The reliable, self-consistent signal is the courier's actual traveled
    # distance: receipt point -> sign-off point. Mean ~5.8km, max ~15km
    # across all five cities — a believable last-mile trip distance.
    df["trip_distance_km"] = _haversine_km(
        df["receipt_lat"], df["receipt_lng"], df["sign_lat"], df["sign_lng"]
    )

    df["receipt_hour"] = df["receipt_time"].dt.hour
    df["receipt_dow"] = df["receipt_time"].dt.day_name()
    df["receipt_date"] = df["receipt_time"].dt.date

    return df.reset_index(drop=True)
