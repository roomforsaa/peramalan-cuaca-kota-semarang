"""Alur eksekusi eksperimen secara end-to-end."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import Config
from .data import load_raw
from .evaluation import (
    expanding_window_backtest,
    flood_risk_percent,
    flood_warning,
    summarize_backtest,
)
from .models import fit_model, linear_formula
from .preprocessing import build_supervised
from .visualization import (
    plot_actual_vs_predicted,
    plot_correlation,
    plot_model_comparison,
    plot_residuals,
    plot_time_series,
)


def run_experiment(
    data_path: str | Path,
    output_dir: str | Path | None = None,
    feature_sets: tuple[str, ...] = ("baseline", "improved"),
    model_kind: str = "linear",
    config: Config | None = None,
) -> dict:
    """Menjalankan seluruh eksperimen dan menulis hasil ke disk.

    Parameters
    ----------
    data_path:
        Jalur data mentah.
    output_dir:
        Direktori hasil. Default ``results/``.
    feature_sets:
        Set fitur yang dibandingkan.
    model_kind:
        ``"linear"`` atau ``"ridge"``.
    config:
        Konfigurasi proyek.

    Returns
    -------
    dict
        Ringkasan metrik, prediksi backtest, dan rumus model.
    """

    config = config or Config()
    output_dir = Path(output_dir or config.output_dir)
    figure_dir = output_dir / "figures"
    table_dir = output_dir / "tables"
    figure_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    raw = load_raw(data_path)
    clean = raw.replace(list(config.sentinels), float("nan")).drop(
        columns=["ddd_car"], errors="ignore"
    )

    plot_time_series(clean, figure_dir / "01_curah_hujan.png", column="RR")

    correlation_columns = [
        column for column in config.base_features if column in clean.columns
    ]
    plot_correlation(clean[correlation_columns], figure_dir / "02_korelasi.png")

    summaries: list[dict] = []
    prediction_frames: list[pd.DataFrame] = []

    for feature_set in feature_sets:
        test_df = expanding_window_backtest(
            clean,
            feature_set=feature_set,
            config=config,
            model_kind=model_kind,
        )
        fold_metrics, overall = summarize_backtest(test_df)

        overall["feature_set"] = feature_set
        summaries.append(overall)

        test_df = test_df.copy()
        test_df["feature_set"] = feature_set
        prediction_frames.append(test_df)

        fold_metrics.to_csv(
            table_dir / f"metrik_fold_{feature_set}.csv",
            index=False,
        )
        plot_actual_vs_predicted(
            test_df,
            figure_dir / f"03_prediksi_{feature_set}.png",
        )
        plot_residuals(
            test_df,
            figure_dir / f"04_residu_{feature_set}.png",
        )

    # Pembanding klaim: prediksi rata-rata latih (climatology sederhana).
    naive_df = expanding_window_backtest(
        clean,
        feature_set="improved",
        config=config,
        model_kind="naive",
    )
    naive_fold, naive_overall = summarize_backtest(naive_df)
    naive_overall["feature_set"] = "naive"
    summaries.append(naive_overall)
    naive_df = naive_df.copy()
    naive_df["feature_set"] = "naive"
    prediction_frames.append(naive_df)
    naive_fold.to_csv(table_dir / "metrik_fold_naive.csv", index=False)
    plot_actual_vs_predicted(
        naive_df,
        figure_dir / "03_prediksi_naive.png",
    )

    summary = pd.DataFrame.from_records(summaries)
    summary.to_csv(table_dir / "metrik_summary.csv", index=False)

    predictions = pd.concat(prediction_frames, ignore_index=True)
    predictions.to_csv(table_dir / "prediksi_backtest.csv", index=False)

    improved_predictions = predictions[predictions["feature_set"] == "improved"]
    max_predicted = float(improved_predictions["predicted"].max())
    risk = flood_risk_percent(max_predicted, config.flood_threshold_mm)
    warning = flood_warning(max_predicted, config.flood_threshold_mm)
    (table_dir / "analisis_banjir.txt").write_text(
        "Analisis heuristik potensi banjir\n"
        "--------------------------------\n"
        f"Prediksi curah hujan tertinggi backtest (improved): {max_predicted:.2f} mm\n"
        f"Ambang heuristik: {config.flood_threshold_mm:.2f} mm\n"
        f"Persentase potensi banjir: {risk:.2f}%\n"
        f"Label: {warning}\n"
        "Catatan: ambang 46 mm tidak berasal dari data kejadian banjir.\n",
        encoding="utf-8",
    )

    formulas: dict[str, str] = {}
    for feature_set in feature_sets:
        X, y, _ = build_supervised(clean, feature_set, config)
        model = fit_model(X, y, model_kind)
        formulas[feature_set] = linear_formula(model, list(X.columns))

    (table_dir / "rumus_model.txt").write_text(
        "\n\n".join(f"[{name}]\n{formula}" for name, formula in formulas.items()),
        encoding="utf-8",
    )

    plot_model_comparison(summary, figure_dir / "05_perbandingan_model.png")

    return {
        "summary": summary,
        "predictions": predictions,
        "formulas": formulas,
        "output_dir": output_dir,
    }
