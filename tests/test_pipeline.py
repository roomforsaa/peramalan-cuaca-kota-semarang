"""Uji alur eksekusi end-to-end pada data sintetis."""

from pathlib import Path

import numpy as np
import pandas as pd

from weather_semarang.config import Config
from weather_semarang.pipeline import run_experiment


def synthetic_frame(rows: int = 400, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2020-01-01", periods=rows, freq="D")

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


def test_run_experiment_writes_expected_outputs(tmp_path: Path) -> None:
    data = synthetic_frame()
    data_path = tmp_path / "data.csv"
    data.to_csv(data_path, index=True)

    output = tmp_path / "results"
    result = run_experiment(
        data_path=data_path,
        output_dir=output,
        config=Config(initial_train_rows=150, step_rows=60),
    )

    assert len(result["summary"]) == 3
    assert set(result["summary"]["feature_set"]) == {
        "baseline",
        "improved",
        "naive",
    }
    assert (output / "tables" / "metrik_summary.csv").exists()
    assert (output / "tables" / "rumus_model.txt").exists()
    assert (output / "tables" / "analisis_banjir.txt").exists()
    assert (output / "figures" / "01_curah_hujan.png").exists()
    assert (output / "figures" / "05_perbandingan_model.png").exists()


def test_run_experiment_with_ridge(tmp_path: Path) -> None:
    data = synthetic_frame()
    data_path = tmp_path / "data.csv"
    data.to_csv(data_path, index=True)

    output = tmp_path / "results_ridge"
    result = run_experiment(
        data_path=data_path,
        output_dir=output,
        model_kind="ridge",
        config=Config(initial_train_rows=150, step_rows=60),
    )

    assert len(result["summary"]) == 3
    assert (output / "tables" / "metrik_summary.csv").exists()
