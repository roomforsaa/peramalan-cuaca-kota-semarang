"""Evaluasi model dan backtest jendela memperluas."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import Config
from .models import fit_model, predict_nonnegative
from .preprocessing import build_supervised


def regression_metrics(y_true, y_pred, epsilon: float = 1e-12) -> dict:
    """Menghitung metrik regresi standar.

    Parameters
    ----------
    y_true, y_pred:
        Vektor aktual dan prediksi dengan panjang sama.
    epsilon:
        Ambang untuk menilai apakah nilai aktual dianggap nol saat
        menghitung MAPE. Nilai aktual yang lebih kecil dari epsilon
        diabaikan dalam rata-rata MAPE.

    Returns
    -------
    dict
        Kunci ``n``, ``rmse``, ``mae``, ``tae``, ``mape``, ``r2``,
        ``mean_bias``, dan ``mape_mean_bias``.

    Notes
    -----
    ``mape`` adalah MAPE standar, yaitu rata-rata absolut galat
    persentase per pengamatan. ``mape_mean_bias`` adalah rumus yang
    dipakai notebook asli, yaitu selisih rata-rata aktual dan prediksi
    dibagi rata-rata aktual. Keduanya tidak sama dan keduanya
    dilaporkan agar dapat dibandingkan.
    """

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    if y_true.shape != y_pred.shape:
        raise ValueError("Panjang y_true dan y_pred harus sama.")
    if y_true.size == 0:
        raise ValueError("Data uji tidak boleh kosong.")

    error = y_pred - y_true
    absolute_error = np.abs(error)
    ss_residual = float(np.sum(error**2))
    ss_total = float(np.sum((y_true - y_true.mean()) ** 2))

    r2 = 1.0 - ss_residual / ss_total if ss_total > 0 else float("nan")

    nonzero = np.abs(y_true) > epsilon
    if nonzero.any():
        mape = float(
            np.mean(absolute_error[nonzero] / np.abs(y_true[nonzero])) * 100.0
        )
    else:
        mape = float("nan")

    mean_actual = float(y_true.mean())
    if mean_actual != 0:
        mape_mean_bias = float(
            abs((mean_actual - float(y_pred.mean())) / mean_actual) * 100.0
        )
    else:
        mape_mean_bias = float("nan")

    return {
        "n": int(y_true.size),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "mae": float(np.mean(absolute_error)),
        "tae": float(np.sum(absolute_error)),
        "mape": mape,
        "r2": r2,
        "mean_bias": float(np.mean(error)),
        "mape_mean_bias": mape_mean_bias,
    }


def expanding_window_backtest(
    df: pd.DataFrame,
    feature_set: str = "improved",
    config: Config | None = None,
    model_kind: str = "linear",
) -> pd.DataFrame:
    """Menjalankan backtest jendela memperluas tanpa shuffling.

    Model dilatih ulang pada setiap blok uji menggunakan seluruh data
    sebelum blok tersebut. Ini meniru prosedur penggunaan aktual: saat
    memprediksi masa depan, model hanya dapat melihat data historis.

    Parameters
    ----------
    df:
        Data bersih.
    feature_set:
        ``"baseline"`` atau ``"improved"``.
    config:
        Konfigurasi proyek.
    model_kind:
        ``"linear"`` atau ``"ridge"``.

    Returns
    -------
    pandas.DataFrame
        Kolom ``fold``, ``date``, ``actual``, dan ``predicted``.
    """

    config = config or Config()
    X, y, index = build_supervised(df, feature_set, config)

    n = len(X)
    start = config.initial_train_rows
    if start >= n:
        start = max(1, n // 2)

    records: list[dict] = []
    fold = 0

    for train_end in range(start, n, config.step_rows):
        test_end = min(train_end + config.step_rows, n)
        if test_end <= train_end:
            break

        model = fit_model(X.iloc[:train_end], y.iloc[:train_end], model_kind)
        predictions = predict_nonnegative(model, X.iloc[train_end:test_end])

        fold += 1
        for date, actual, predicted in zip(
            index[train_end:test_end],
            y.iloc[train_end:test_end],
            predictions,
            strict=True,
        ):
            records.append(
                {
                    "fold": fold,
                    "date": date,
                    "actual": float(actual),
                    "predicted": float(predicted),
                }
            )

    if not records:
        raise ValueError("Backtest tidak menghasilkan sampel uji.")

    return pd.DataFrame.from_records(records)


def flood_risk_percent(
    predicted_mm: float,
    threshold_mm: float = 46.0,
) -> float:
    """Menghitung persentase potensi banjir secara heuristik.

    Nilai ``threshold_mm`` adalah ambang 46 mm yang dipakai notebook asli.
    Ambang ini tidak berasal dari analisis kejadian banjir dan harus
    dianggap sebagai ilustrasi, bukan patokan operasional.

    Parameters
    ----------
    predicted_mm:
        Prediksi curah hujan (mm).
    threshold_mm:
        Ambang curah hujan untuk persentase banjir.

    Returns
    -------
    float
        Persentase antara 0 dan 100.
    """

    if threshold_mm <= 0:
        raise ValueError("Ambang curah hujan harus positif.")
    return float(min(100.0, max(0.0, predicted_mm / threshold_mm * 100.0)))


def flood_warning(
    predicted_mm: float,
    threshold_mm: float = 46.0,
) -> str:
    """Memberikan label peringatan banjir berbasis heuristik.

    Label ditetapkan pada persentase <= 50 (tidak berpotensi), <= 75
    (genangan/selokan meluap), dan > 75 (berpotensi banjir).
    """

    percentage = flood_risk_percent(predicted_mm, threshold_mm)
    if percentage <= 50:
        return "tidak berpotensi banjir"
    if percentage <= 75:
        return "berpotensi terdapat genangan/selokan meluap"
    return "berpotensi banjir"


def summarize_backtest(
    test_df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    """Meringkas metrik per fold dan metrik keseluruhan backtest.

    Returns
    -------
    tuple
        ``(fold_metrics, overall_metrics)``. ``fold_metrics`` berisi
        satu baris per fold; ``overall_metrics`` adalah metrik gabungan.
    """

    rows: list[dict] = []

    for fold, group in test_df.groupby("fold", sort=True):
        metrics = regression_metrics(group["actual"], group["predicted"])
        metrics["fold"] = int(fold)
        metrics["start"] = str(group["date"].min().date())
        metrics["end"] = str(group["date"].max().date())
        rows.append(metrics)

    overall = regression_metrics(test_df["actual"], test_df["predicted"])
    overall["fold"] = "all"
    overall["start"] = str(test_df["date"].min().date())
    overall["end"] = str(test_df["date"].max().date())

    return pd.DataFrame.from_records(rows), overall
