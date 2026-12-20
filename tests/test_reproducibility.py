"""Uji determinisme hasil eksperimen pada data sintetis."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from weather_semarang.config import Config
from weather_semarang.pipeline import run_experiment


def synthetic_frame(rows: int = 350, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2021-01-01", periods=rows, freq="D")

    data = pd.DataFrame(
        {
            "Tn": 24.0 + rng.normal(0, 1.0, rows),
            "Tx": 33.0 + rng.normal(0, 1.0, rows),
            "Tavg": 28.5 + rng.normal(0, 1.0, rows),
            "RH_avg": 80.0 + rng.normal(0, 5.0, rows),
            "RR": np.clip(rng.normal(4.0, 5.0, rows), 0.0, None),
            "ss": rng.uniform(0.0, 12.0, rows),
            "ff_x": rng.uniform(2.0, 10.0, rows),
            "ddd_x": rng.uniform(0.0, 360.0, rows),
            "ff_avg": rng.uniform(0.0, 8.0, rows),
            "ddd_car": rng.uniform(0.0, 360.0, rows),
        },
        index=dates,
    )
    data.index.name = "Tanggal"
    return data


def test_experiment_is_deterministic(tmp_path: Path) -> None:
    data = synthetic_frame()
    data_a = tmp_path / "a.csv"
    data_b = tmp_path / "b.csv"
    data.to_csv(data_a, index=True)
    data.to_csv(data_b, index=True)

    config = Config(initial_train_rows=150, step_rows=60)
    result_a = run_experiment(data_a, tmp_path / "out_a", config=config)
    result_b = run_experiment(data_b, tmp_path / "out_b", config=config)

    summary_a = result_a["summary"].set_index("feature_set")
    summary_b = result_b["summary"].set_index("feature_set")

    assert list(summary_a.index) == list(summary_b.index)

    for name in summary_a.index:
        assert summary_a.loc[name, "rmse"] == pytest.approx(
            summary_b.loc[name, "rmse"]
        )
        assert summary_a.loc[name, "mae"] == pytest.approx(
            summary_b.loc[name, "mae"]
        )
        assert summary_a.loc[name, "r2"] == pytest.approx(summary_b.loc[name, "r2"])
