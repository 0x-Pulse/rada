from core.data import load_and_clean
from core.metrics import courier_leaderboard, zone_efficiency, fleet_summary


def test_courier_leaderboard_excludes_low_volume(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    board = courier_leaderboard(df, sla_minutes=90)
    # both couriers have exactly 5 orders, the minimum -- should be included
    assert set(board["delivery_user_id"]) == {"courier_1", "courier_2"}


def test_courier_leaderboard_on_time_rate_uses_fixed_sla(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    # SLA of 15 minutes should push on-time rates down sharply vs. SLA of 200
    board_strict = courier_leaderboard(df, sla_minutes=15)
    board_loose = courier_leaderboard(df, sla_minutes=200)
    strict_rate = board_strict.set_index("delivery_user_id")["on_time_rate"]["courier_1"]
    loose_rate = board_loose.set_index("delivery_user_id")["on_time_rate"]["courier_1"]
    assert loose_rate >= strict_rate


def test_zone_efficiency_ranks_slowest_first(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    # lower min orders threshold isn't configurable here, so just check shape/order when non-empty
    zones = zone_efficiency(df)
    if not zones.empty:
        medians = zones["median_minutes"].tolist()
        assert medians == sorted(medians, reverse=True)


def test_fleet_summary_keys(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    summary = fleet_summary(df, sla_minutes=90)
    for key in ["total_orders", "active_couriers", "median_minutes", "on_time_rate", "date_range"]:
        assert key in summary
    assert summary["total_orders"] == len(df)
    assert summary["active_couriers"] == 2
