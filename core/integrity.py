"""
core/integrity.py

Integrity triage: flags deliveries with an unusually large courier trip
distance (receipt point -> sign-off point) relative to the rest of the
fleet, for a dispatcher to review before payout or dispute resolution.

Revision note (kept intentionally, not smoothed over): the original design
compared the sign-off point to `poi_lat/poi_lng` (the labeled delivery
point) and flagged anything more than ~1km away. On inspection, `poi`
coordinates turned out to be decorrelated from receipt/sign coordinates
for the same order -- routinely hundreds of kilometers apart, which isn't
a plausible last-mile trip. That made the original threshold meaningless
(it flagged ~99.5% of all orders, i.e. it flagged nothing selectively).

This version drops `poi` from the integrity signal and flags relative to
the fleet's own trip-distance distribution instead: an order whose
receipt-to-sign distance sits in the top slice of all orders is unusual
*for this fleet*, not against an unreliable absolute reference. This is a
weaker claim than "GPS-verified fraud" -- it is deliberately framed as
"needs a human look," not "confirmed issue."
"""

from __future__ import annotations

import pandas as pd

# Percentile cutoffs against the fleet's trip-distance distribution.
REVIEW_PERCENTILE = 0.95
SEVERE_PERCENTILE = 0.99


def flag_integrity_issues(
    df: pd.DataFrame,
    review_percentile: float = REVIEW_PERCENTILE,
    severe_percentile: float = SEVERE_PERCENTILE,
) -> pd.DataFrame:
    """Adds integrity_flag (bool) and integrity_severity (str) columns,
    based on where each order's trip_distance_km falls in the fleet-wide
    distribution."""
    out = df.copy()
    review_cut = out["trip_distance_km"].quantile(review_percentile)
    severe_cut = out["trip_distance_km"].quantile(severe_percentile)

    out["integrity_flag"] = out["trip_distance_km"] > review_cut
    out["integrity_severity"] = pd.cut(
        out["trip_distance_km"],
        bins=[-0.01, review_cut, severe_cut, float("inf")],
        labels=["clean", "review", "severe"],
    )
    return out


def triage_queue(df: pd.DataFrame, limit: int = 50) -> pd.DataFrame:
    """Ranked worklist of the largest-trip-distance orders, for a
    dispatcher to review. Sorted worst first."""
    cols = [
        "order_id",
        "delivery_user_id",
        "from_city_name",
        "from_dipan_id",
        "receipt_time",
        "sign_time",
        "trip_distance_km",
        "integrity_severity",
        "delivery_time_minutes",
    ]
    flagged = df[df.get("integrity_flag", False) == True]  # noqa: E712
    flagged = flagged.sort_values("trip_distance_km", ascending=False)
    return flagged[cols].head(limit).reset_index(drop=True)


def integrity_summary(df: pd.DataFrame) -> dict:
    total = len(df)
    flagged = int(df.get("integrity_flag", pd.Series(dtype=bool)).sum())
    severe = int((df.get("integrity_severity", pd.Series(dtype=object)) == "severe").sum())
    return {
        "total_orders": total,
        "flagged": flagged,
        "flag_rate": round(flagged / total * 100, 2) if total else 0.0,
        "severe": severe,
    }
