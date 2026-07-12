from core.data import load_and_clean
from core.integrity import flag_integrity_issues, triage_queue, integrity_summary


def test_flag_integrity_issues_flags_the_known_outlier(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    # order_id 8 was hand-built with a sign-off point ~100km from receipt,
    # while every other row is ~0.1km -- it must be the top-flagged row.
    flagged = flag_integrity_issues(df, review_percentile=0.8)
    top = flagged.sort_values("trip_distance_km", ascending=False).iloc[0]
    assert top["order_id"] == 8
    assert bool(top["integrity_flag"]) is True


def test_flag_integrity_issues_severity_ordering(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    flagged = flag_integrity_issues(df, review_percentile=0.5, severe_percentile=0.85)
    severities = flagged["integrity_severity"].value_counts()
    # the known outlier should land in "severe", not just "review"
    outlier_row = flagged[flagged["order_id"] == 8].iloc[0]
    assert outlier_row["integrity_severity"] == "severe"


def test_triage_queue_sorted_worst_first(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    flagged = flag_integrity_issues(df, review_percentile=0.5)
    queue = triage_queue(flagged, limit=10)
    distances = queue["trip_distance_km"].tolist()
    assert distances == sorted(distances, reverse=True)


def test_integrity_summary_counts_match(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    flagged = flag_integrity_issues(df, review_percentile=0.8)
    summary = integrity_summary(flagged)
    assert summary["flagged"] == int(flagged["integrity_flag"].sum())
    assert summary["total_orders"] == len(flagged)
