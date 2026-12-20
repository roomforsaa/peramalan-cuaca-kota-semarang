"""Uji pembentukan fitur dan target."""

from pathlib import Path

import pandas as pd
import pytest

from weather_semarang.config import Config
from weather_semarang.data import clean_raw, load_raw
from weather_semarang.preprocessing import build_supervised

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "weather_semarang.csv"
)


def test_baseline_has_eight_features():
    df = load_raw(DATA_PATH)
    X, y, index = build_supervised(df, "baseline")

    assert X.shape[1] == 8
    assert list(X.columns) == list(Config().base_features)
    assert len(X) == len(y) == len(index)
    assert X.notna().all().all()
    assert y.notna().all()


def test_improved_has_ten_features_and_lag_columns():
    df = load_raw(DATA_PATH)
    X, _, _ = build_supervised(df, "improved")

    assert X.shape[1] == 10
    assert "RR_lag1" in X.columns
    assert "ddd_x_lag1" in X.columns
    assert X.notna().all().all()


def test_target_is_next_day_rainfall():
    df = load_raw(DATA_PATH)
    clean = clean_raw(df, (8888, 9999))
    X, y, index = build_supervised(df, "improved")

    # Pilih tanggal yang kejadiannya jelas dan berikutnya tidak hilang.
    for date in index[100:150]:
        next_day = date + pd.Timedelta(days=1)
        if next_day in clean.index and pd.notna(clean.loc[next_day, "RR"]):
            assert y.loc[date] == pytest.approx(clean.loc[next_day, "RR"])
            return

    pytest.skip("Tidak ada pasangan tanggal yang memenuhi syarat pada data ini.")


def test_target_not_used_as_feature():
    df = load_raw(DATA_PATH)
    X, _, _ = build_supervised(df, "improved")
    assert "target_RR" not in X.columns
    assert "RR" in X.columns  # RR hari ini boleh dipakai untuk memprediksi besok
