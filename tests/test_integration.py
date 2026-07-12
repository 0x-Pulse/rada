"""
tests/test_integration.py

Runs the full pipeline against the real dataset if it's present, as a
sanity check beyond the synthetic fixtures. Skips cleanly in CI/fresh
clones where the (gitignored) data file isn't there.
"""

import os

import pytest

from core.data import load_and_clean
from core.metrics import courier_leaderboard, zone_efficiency, fleet_summary
from core.integrity import flag_integrity_issues, integrity_summary
from core.insights import generate_signals

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "delivery_five_cities_tanzania.csv")


@pytest.mark.skipif(not os.path.exists(DATA_PATH), reason="real dataset not present in this environment")
def test_full_pipeline_runs_without_error():
    df = load_and_clean(DATA_PATH)
    assert len(df) > 0

    df = flag_integrity_issues(df)
    isum = integrity_summary(df)
    # a percentile-based flag with review_percentile=0.95 should flag roughly 5%
    assert 3.0 < isum["flag_rate"] < 8.0

    summary = fleet_summary(df, sla_minutes=90)
    assert summary["active_couriers"] > 0

    board = courier_leaderboard(df, sla_minutes=90)
    assert not board.empty

    zones = zone_efficiency(df)
    assert not zones.empty

    signals = generate_signals(df, sla_minutes=90)
    assert len(signals) > 0
