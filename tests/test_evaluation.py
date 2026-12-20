"""Uji metrik dan backtest."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from weather_semarang.config import Config
from weather_semarang.evaluation import (
    expanding_window_backtest,
    regression_metrics,
    summarize_backtest,
)

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "weather_semarang.csv"
)


def test_regression_metrics_known_values():
    metrics = regression_metrics([1.0, 2.0, 3.0], [1.0, 2.0, 4.0])

    assert metrics["n"] == 3
    assert metrics["rmse"] == pytest.approx(np.sqrt(1 / 3))
    assert metrics["mae"] == pytest.approx(1 / 3)
    assert metrics["tae"] == pytest.approx(1.0)
    assert metrics["r2"] == pytest.approx(0.5)
    assert metrics["mean_bias"] == pytest.approx(1 / 3)


def test_regression_metrics_mape_uses_absolute_percentage_error():
    metrics = regression_metrics([100.0, 200.0, 300.0], [110.0, 180.0, 330.0])
    expected = np.mean([10 / 100, 20 / 200, 30 / 300]) * 100
    assert metrics["mape"] == pytest.approx(expected)


def test_regression_metrics_handles_zero_actual():
    metrics = regression_metrics([0.0, 10.0], [5.0, 12.0])
    assert np.isfinite(metrics["mape"])


def test_mape_mean_bias_differs_from_standard_mape():
    metrics = regression_metrics([10.0, 20.0], [12.0, 18.0])
    assert metrics["mape"] != pytest.approx(metrics["mape_mean_bias"])


def test_backtest_produces_nonnegative_predictions():
    df = pd.read_csv(DATA_PATH, index_col="Tanggal", parse_dates=True)
    config = Config(initial_train_rows=1000, step_rows=120)
    test_df = expanding_window_backtest(df, "improved", config)

    assert len(test_df) > 0
    assert (test_df["predicted"] >= 0).all()
    assert test_df["actual"].notna().all()
    assert test_df["predicted"].notna().all()
    assert test_df["fold"].nunique() >= 2


def test_summarize_backtest_has_aggregate_row():
    df = pd.read_csv(DATA_PATH, index_col="Tanggal", parse_dates=True)
    config = Config(initial_train_rows=1000, step_rows=120)
    test_df = expanding_window_backtest(df, "baseline", config)
    fold_metrics, overall = summarize_backtest(test_df)

    assert len(fold_metrics) >= 2
    assert overall["fold"] == "all"
    assert overall["n"] == len(test_df)


def test_feature_sets_share_same_test_dates():
    df = pd.read_csv(DATA_PATH, index_col="Tanggal", parse_dates=True)
    config = Config(initial_train_rows=1000, step_rows=120)

    baseline = expanding_window_backtest(df, "baseline", config)
    improved = expanding_window_backtest(df, "improved", config)

    assert baseline["date"].equals(improved["date"])
    assert len(baseline) == len(improved)
