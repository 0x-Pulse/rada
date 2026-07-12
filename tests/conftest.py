"""
tests/conftest.py

A small, hand-built synthetic dataset instead of loading the full CSV for
every test. Fast, deterministic, and each row is chosen to exercise a
specific case (on-time, late, integrity outlier, missing-year timestamp).
"""

import io

import pandas as pd
import pytest


RAW_CSV = """order_id,from_dipan_id,from_city_name,delivery_user_id,poi_lng,poi_lat,aoi_id,typecode,receipt_time,receipt_lng,receipt_lat,sign_time,sign_lng,sign_lat,ds
1,depot_a,Dodoma,courier_1,35.75,-6.17,aoi_1,tc_1,03-01 08:00:00,35.74,-6.16,03-01 08:30:00,35.741,-6.161,20230301
2,depot_a,Dodoma,courier_1,35.75,-6.17,aoi_1,tc_1,03-01 09:00:00,35.74,-6.16,03-01 11:00:00,35.742,-6.162,20230301
3,depot_a,Dodoma,courier_1,35.75,-6.17,aoi_1,tc_1,03-02 08:00:00,35.74,-6.16,03-02 08:20:00,35.741,-6.161,20230302
4,depot_a,Dodoma,courier_1,35.75,-6.17,aoi_1,tc_1,03-02 09:00:00,35.74,-6.16,03-02 09:25:00,35.740,-6.160,20230302
5,depot_a,Dodoma,courier_1,35.75,-6.17,aoi_1,tc_1,03-03 08:00:00,35.74,-6.16,03-03 08:15:00,35.741,-6.161,20230303
6,depot_b,Mwanza,courier_2,32.90,-2.51,aoi_2,tc_2,03-01 08:00:00,32.91,-2.52,03-01 08:20:00,32.911,-2.521,20230301
7,depot_b,Mwanza,courier_2,32.90,-2.51,aoi_2,tc_2,03-01 10:00:00,32.91,-2.52,03-01 10:25:00,32.912,-2.522,20230301
8,depot_b,Mwanza,courier_2,32.90,-2.51,aoi_2,tc_2,03-02 08:00:00,32.91,-2.52,03-02 09:45:00,33.500,-3.100,20230302
9,depot_b,Mwanza,courier_2,32.90,-2.51,aoi_2,tc_2,03-02 10:00:00,32.91,-2.52,03-02 10:22:00,32.911,-2.521,20230302
10,depot_b,Mwanza,courier_2,32.90,-2.51,aoi_2,tc_2,03-03 08:00:00,32.91,-2.52,03-03 08:18:00,32.910,-2.520,20230303
"""


@pytest.fixture
def raw_csv_buffer():
    return io.StringIO(RAW_CSV)
