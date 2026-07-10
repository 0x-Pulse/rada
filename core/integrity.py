"""
core/integrity.py

GPS-integrity triage: flags deliveries where the recorded sign-off location
is implausibly far from the actual delivery point (poi).

This intentionally replaces the six-method statistical anomaly ensemble
from the earlier prototype. That ensemble combined Isolation Forest, One-
Class SVM, Elliptic Envelope, LOF, and two z-score rules into one weighted
score with no ground truth to validate the weights against. It couldn't
answer "anomalous compared to what" under questioning.

This module answers one specific, explainable question instead: was the
courier physically near the delivery point when they marked it delivered?
That's a direct, defensible signal for dispute resolution and payout
review — not a proxy for "something about this order looks statistically
unusual."
"""

from __future__ import annotations

import pandas as pd

# Deviation thresholds in kilometers. These are operational judgment calls,
# not statistically derived — exposed as constants so they're easy to tune
# against a real operator's dispute data once available.
FLAG_THRESHOLD_KM = 1.0
SEVERE_THRESHOLD_KM = 5.0


def flag_integrity_issues(
    df: pd.DataFrame,
    flag_threshold_km: float = FLAG_THRESHOLD_KM,
    severe_threshold_km: float = SEVERE_THRESHOLD_KM,
) -> pd.DataFrame:
    """Adds integrity_flag (bool) and integrity_severity (str) columns."""
    out = df.copy()
    out["integrity_flag"] = out["gps_deviation_km"] > flag_threshold_km
    out["integrity_severity"] = pd.cut(
        out["gps_deviation_km"],
        bins=[-0.01, flag_threshold_km, severe_threshold_km, float("inf")],
        labels=["clean", "review", "severe"],
    )
    return out


def triage_queue(df: pd.DataFrame, limit: int = 50) -> pd.DataFrame:
    """Ranked worklist of the most severe integrity issues, for a dispatcher
    to review this morning. Sorted by deviation distance, worst first."""
    cols = [
        "order_id",
        "delivery_user_id",
        "from_city_name",
        "from_dipan_id",
        "receipt_time",
        "sign_time",
        "gps_deviation_km",
        "integrity_severity",
        "delivery_time_minutes",
    ]
    flagged = df[df.get("integrity_flag", False) == True]  # noqa: E712
    flagged = flagged.sort_values("gps_deviation_km", ascending=False)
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
