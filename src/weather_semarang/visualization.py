"""Visualisasi hasil eksperimen."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def _save(fig, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_time_series(
    df: pd.DataFrame,
    path: str | Path,
    column: str = "RR",
) -> None:
    """Memplot deret waktu satu variabel, dengan hilang sebagai celah."""

    figure, axis = plt.subplots(figsize=(12, 4))
    axis.plot(df.index, df[column], linewidth=0.8, label=column)
    axis.set_title(f"Deret waktu {column}")
    axis.set_xlabel("Tanggal")
    axis.set_ylabel(column)
    axis.grid(alpha=0.3)
    axis.legend()
    _save(figure, path)


def plot_correlation(df: pd.DataFrame, path: str | Path) -> None:
    """Memplot matriks korelasi dengan heatmap."""

    correlation = df.corr(numeric_only=True)
    figure, axis = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        correlation,
        annot=True,
        fmt=".2f",
        cmap="YlGnBu",
        square=True,
        ax=axis,
    )
    axis.set_title("Matriks korelasi variabel cuaca")
    _save(figure, path)


def plot_actual_vs_predicted(
    test_df: pd.DataFrame,
    path: str | Path,
) -> None:
    """Memplot aktual dan prediksi sepanjang waktu backtest."""

    figure, axis = plt.subplots(figsize=(12, 4))
    axis.plot(test_df["date"], test_df["actual"], label="Aktual", linewidth=1)
    axis.plot(
        test_df["date"],
        test_df["predicted"],
        label="Prediksi",
        linewidth=1,
        alpha=0.8,
    )
    axis.set_title("Aktual versus prediksi backtest")
    axis.set_xlabel("Tanggal")
    axis.set_ylabel("Curah hujan (mm)")
    axis.grid(alpha=0.3)
    axis.legend()
    _save(figure, path)


def plot_residuals(
    test_df: pd.DataFrame,
    path: str | Path,
) -> None:
    """Memplot prediksi versus residual untuk memeriksa heteroskedastisitas."""

    residuals = test_df["actual"] - test_df["predicted"]
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.scatter(test_df["predicted"], residuals, alpha=0.6, s=18)
    axis.axhline(0.0, color="red", linewidth=1)
    axis.set_title("Residual terhadap prediksi")
    axis.set_xlabel("Prediksi curah hujan (mm)")
    axis.set_ylabel("Residual (aktual - prediksi, mm)")
    axis.grid(alpha=0.3)
    _save(figure, path)


def plot_model_comparison(summary: pd.DataFrame, path: str | Path) -> None:
    """Memplot perbandingan RMSE dan MAE antar-set fitur."""

    metrics = summary[summary["fold"].astype(str) == "all"].copy()
    if metrics.empty:
        raise ValueError("Ringkasan tidak memiliki baris keseluruhan.")

    x_positions = range(len(metrics))
    width = 0.35

    figure, axis = plt.subplots(figsize=(9, 5))
    axis.bar(
        [position - width / 2 for position in x_positions],
        metrics["rmse"],
        width=width,
        label="RMSE",
    )
    axis.bar(
        [position + width / 2 for position in x_positions],
        metrics["mae"],
        width=width,
        label="MAE",
    )
    axis.set_xticks(list(x_positions))
    axis.set_xticklabels(metrics["feature_set"], rotation=0)
    axis.set_ylabel("Milimeter")
    axis.set_title("Perbandingan RMSE dan antar-set fitur")
    axis.legend()
    axis.grid(axis="y", alpha=0.3)
    _save(figure, path)
