"""
core/geo.py

Map data prep. Uses receipt/sign coordinates only — poi is excluded here
for the same reason it's excluded from the integrity signal (see
core/integrity.py docstring): it's decorrelated from the other coordinates
in this dataset and would produce a misleading map.
"""

from __future__ import annotations

import pandas as pd


def delivery_points(df: pd.DataFrame, sample: int = 8000) -> pd.DataFrame:
    """Sign-off points for map plotting, capped for render performance."""
    points = df[["sign_lat", "sign_lng", "from_city_name", "delivery_time_minutes", "integrity_severity"]].copy()
    points = points.rename(columns={"sign_lat": "lat", "sign_lng": "lng"})
    if len(points) > sample:
        points = points.sample(sample, random_state=42)
    return points.reset_index(drop=True)


def city_centroids(df: pd.DataFrame) -> pd.DataFrame:
    """Approximate city centers from the sign-off points, for map labels."""
    return (
        df.groupby("from_city_name")[["sign_lat", "sign_lng"]]
        .median()
        .rename(columns={"sign_lat": "lat", "sign_lng": "lng"})
        .reset_index()
    )
