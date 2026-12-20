"""Pembentukan data terstruktur untuk pemodelan curah hujan."""

from __future__ import annotations

import pandas as pd

from .config import Config
from .data import clean_raw


def _validate_feature_set(feature_set: str) -> None:
    if feature_set not in {"baseline", "improved"}:
        raise ValueError(
            "feature_set harus 'baseline' atau 'improved', "
            f"bukan {feature_set!r}"
        )


def _build_union(
    df: pd.DataFrame,
    config: Config,
) -> tuple[pd.DataFrame, pd.Series, pd.Index]:
    """Membangun satu himpunan baris bersama untuk semua set fitur.

    Gabungan ini memuat semua prediktor saat ini dan lag satu hari untuk
    seluruh fitur dasar. Menggunakan satu himpunan baris memastikan
    perbandingan model diperoleh pada tanggal uji yang sama.
    """

    data = clean_raw(df, config.sentinels).copy()

    for column in config.base_features:
        data[f"{column}_lag1"] = data[column].shift(1)

    features = list(config.base_features) + [
        f"{column}_lag1" for column in config.base_features
    ]
    data["target_RR"] = data[config.target].shift(-1)

    X_all = data[features].copy()
    y = data["target_RR"].copy()

    valid = X_all.notna().all(axis=1) & y.notna()
    return X_all.loc[valid], y.loc[valid], X_all.index[valid]


def build_supervised(
    df: pd.DataFrame,
    feature_set: str = "improved",
    config: Config | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.Index]:
    """Membangun matriks prediktor dan target hujan hari berikutnya.

    Untuk set ``baseline``, delapan variabel saat ini menjadi prediktor.
    Untuk set ``improved``, lima variabel saat ini ditambah lag satu hari
    masing-masing, sehingga tersedia sepuluh prediktor. Target adalah
    curah hujan pada hari berikutnya.

    Selama pembentukan, digunakan himpunan baris bersama agar semua set
    fitur dibandingkan pada tanggal yang sama. Baris dengan nilai hilang
    pada prediktor atau target dibuang; tidak ada imputasi.

    Parameters
    ----------
    df:
        Data bersih hasil :func:`clean_raw`.
    feature_set:
        ``"baseline"`` atau ``"improved"``.
    config:
        Konfigurasi proyek. Jika ``None``, dibuat konfigurasi default.

    Returns
    -------
    tuple
        ``(X, y, index)`` dengan ``X`` sebagai DataFrame prediktor,
        ``y`` sebagai Series target, dan ``index`` sebagai indeks tanggal.
    """

    config = config or Config()
    _validate_feature_set(feature_set)

    X_all, y, index = _build_union(df, config)

    if feature_set == "baseline":
        columns = list(config.base_features)
    else:
        columns = list(config.model_features) + [
            f"{column}_lag1" for column in config.model_features
        ]

    return X_all[columns], y, index
