#!/usr/bin/env python3
"""Eksekusi eksperimen peramalan curah hujan Kota Semarang.

Contoh penggunaan:
    python scripts/run_experiment.py \
        --data data/raw/weather_semarang.csv \
        --output results
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from weather_semarang.config import Config
from weather_semarang.pipeline import run_experiment


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backtest regresi linear untuk curah hujan harian."
    )
    parser.add_argument(
        "--data",
        default="data/raw/weather_semarang.csv",
        help="Jalur file CSV data mentah.",
    )
    parser.add_argument(
        "--output",
        default="results",
        help="Direktori hasil (default: results).",
    )
    parser.add_argument(
        "--model",
        choices=("linear", "ridge"),
        default="linear",
        help="Jenis model (default: linear).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_experiment(
        data_path=Path(args.data),
        output_dir=Path(args.output),
        model_kind=args.model,
        config=Config(),
    )

    summary = result["summary"]
    display = summary[
        ["feature_set", "fold", "n", "rmse", "mae", "mape", "r2", "mape_mean_bias"]
    ].copy()
    pd.set_option("display.width", 180)
    print(display.to_string(index=False))

    print("\nRumus model:")
    for name, formula in result["formulas"].items():
        print(f"[{name}]")
        print(formula)
        print()


if __name__ == "__main__":
    main()
