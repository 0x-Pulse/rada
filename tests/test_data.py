import pandas as pd

from core.data import load_and_clean, _haversine_km


def test_load_and_clean_parses_timestamps(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    assert pd.api.types.is_datetime64_any_dtype(df["receipt_time"])
    assert pd.api.types.is_datetime64_any_dtype(df["sign_time"])
    assert df["receipt_time"].dt.year.eq(2023).all()


def test_load_and_clean_computes_delivery_time(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    row1 = df[df["order_id"] == 1].iloc[0]
    assert row1["delivery_time_minutes"] == 30


def test_load_and_clean_computes_trip_distance_not_zero(raw_csv_buffer):
    df = load_and_clean(raw_csv_buffer)
    assert (df["trip_distance_km"] >= 0).all()
    assert (df["trip_distance_km"] > 0).any()


def test_load_and_clean_raises_on_missing_columns():
    import io
    bad_csv = io.StringIO("order_id,foo\n1,2\n")
    try:
        load_and_clean(bad_csv)
        assert False, "expected ValueError"
    except ValueError as e:
        assert "missing required columns" in str(e).lower()


def test_haversine_zero_distance_same_point():
    d = _haversine_km(pd.Series([-6.17]), pd.Series([35.75]), pd.Series([-6.17]), pd.Series([35.75]))
    assert d.iloc[0] < 1e-6


def test_haversine_known_distance_order_of_magnitude():
    # Dodoma (-6.17, 35.75) to Mwanza (-2.51, 32.90) is roughly 480km
    d = _haversine_km(pd.Series([-6.17]), pd.Series([35.75]), pd.Series([-2.51]), pd.Series([32.90]))
    assert 400 < d.iloc[0] < 550
