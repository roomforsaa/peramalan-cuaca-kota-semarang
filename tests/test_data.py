"""Uji pemuatan dan pembersihan data."""

from pathlib import Path

import pandas as pd

from weather_semarang.data import clean_raw, load_raw

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "weather_semarang.csv"
)


def test_load_raw_shape_and_date_range():
    df = load_raw(DATA_PATH)
    assert df.shape == (2677, 10)
    assert df.index.min() == pd.Timestamp("2017-01-01")
    assert df.index.max() == pd.Timestamp("2024-04-30")
    assert df.index.is_monotonic_increasing


def test_clean_raw_replaces_sentinels_with_nan():
    df = pd.DataFrame({"RR": [0.0, 8888.0, 9999.0, 5.0]})
    clean = clean_raw(df)
    assert clean["RR"].isna().sum() == 2
    assert 8888 not in clean["RR"].dropna().to_numpy()
    assert 9999 not in clean["RR"].dropna().to_numpy()


def test_clean_raw_drops_unused_wind_direction_column():
    df = pd.DataFrame({"RR": [1.0, 2.0], "ddd_car": [10.0, 20.0]})
    clean = clean_raw(df)
    assert "ddd_car" not in clean.columns
    assert list(clean.columns) == ["RR"]


def test_clean_raw_keeps_valid_values():
    df = pd.DataFrame({"RR": [0.0, 12.5, 300.0]})
    clean = clean_raw(df)
    pd.testing.assert_series_equal(clean["RR"], df["RR"])
