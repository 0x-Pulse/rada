"""
core/metrics.py

Courier and zone (depot) performance metrics.

Design note: on-time is measured against a fixed SLA in minutes, not a
quantile of the data itself. A quantile-based threshold means "on time" is
redefined every time the data changes, which makes the metric impossible to
track over time or defend to a non-technical reviewer. A fixed SLA is a
business decision, exposed here as a parameter so ops can set it to match
their actual contract terms.
"""

from __future__ import annotations

import pandas as pd

DEFAULT_SLA_MINUTES = 90


def courier_leaderboard(df: pd.DataFrame, sla_minutes: int = DEFAULT_SLA_MINUTES) -> pd.DataFrame:
    """Per-courier performance table, ranked worst-to-best by on-time rate.

    Columns: delivery_user_id, orders, median_minutes, on_time_rate,
    avg_trip_distance_km, integrity_flag_rate
    """
    g = df.groupby("delivery_user_id")

    out = g.agg(
        orders=("order_id", "count"),
        median_minutes=("delivery_time_minutes", "median"),
        avg_trip_distance_km=("trip_distance_km", "mean"),
    ).reset_index()

    on_time = (
        df.assign(_on_time=df["delivery_time_minutes"] <= sla_minutes)
        .groupby("delivery_user_id")["_on_time"]
        .mean()
        .rename("on_time_rate")
    )
    out = out.merge(on_time, on="delivery_user_id")

    if "integrity_flag" in df.columns:
        flag_rate = df.groupby("delivery_user_id")["integrity_flag"].mean().rename(
            "integrity_flag_rate"
        )
        out = out.merge(flag_rate, on="delivery_user_id")

    out["median_minutes"] = out["median_minutes"].round(1)
    out["avg_trip_distance_km"] = out["avg_trip_distance_km"].round(2)
    out["on_time_rate"] = (out["on_time_rate"] * 100).round(1)
    if "integrity_flag_rate" in out.columns:
        out["integrity_flag_rate"] = (out["integrity_flag_rate"] * 100).round(1)

    # Only rank couriers with enough volume to be a meaningful signal
    out = out[out["orders"] >= 5]

    return out.sort_values("on_time_rate", ascending=True).reset_index(drop=True)


def zone_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    """Per-depot (from_dipan_id) efficiency: volume, median time, avg distance.

    Zone here means depot/dispatch-point, not city — city-level splits in
    this dataset are close to evenly sized and are more likely a labeling
    artifact than a real operational boundary. Depot-level is where a
    dispatcher can actually intervene (re-route, re-staff, re-train).
    """
    g = df.groupby("from_dipan_id")
    out = g.agg(
        orders=("order_id", "count"),
        median_minutes=("delivery_time_minutes", "median"),
        avg_trip_distance_km=("trip_distance_km", "mean"),
        cities=("from_city_name", lambda s: s.mode().iat[0] if not s.mode().empty else "—"),
    ).reset_index()

    out["median_minutes"] = out["median_minutes"].round(1)
    out["avg_trip_distance_km"] = out["avg_trip_distance_km"].round(2)
    out = out[out["orders"] >= 10]

    return out.sort_values("median_minutes", ascending=False).reset_index(drop=True)


def fleet_summary(df: pd.DataFrame, sla_minutes: int = DEFAULT_SLA_MINUTES) -> dict:
    """Top-line numbers for the overview header."""
    on_time_rate = (df["delivery_time_minutes"] <= sla_minutes).mean() * 100
    return {
        "total_orders": int(len(df)),
        "active_couriers": int(df["delivery_user_id"].nunique()),
        "median_minutes": round(df["delivery_time_minutes"].median(), 1),
        "on_time_rate": round(on_time_rate, 1),
        "date_range": (df["receipt_time"].min(), df["receipt_time"].max()),
    }
