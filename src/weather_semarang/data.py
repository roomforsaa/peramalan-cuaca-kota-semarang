"""Pemmuatan dan pembersihan data cuaca harian."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS: tuple = (
    "Tn",
    "Tx",
    "Tavg",
    "RH_avg",
    "RR",
    "ss",
    "ff_x",
    "ddd_x",
    "ff_avg",
    "ddd_car",
)


def load_raw(path: str | Path) -> pd.DataFrame:
    """Memuat data cuaca dari CSV dan memastikan indeks berisi tanggal.

    Parameters
    ----------
    path:
        Jalur file CSV dengan kolom ``Tanggal`` sebagai indeks.

    Returns
    -------
    pandas.DataFrame
        Data yang sudah diurutkan berdasarkan tanggal.

    Raises
    ------
    FileNotFoundError
        Jika file tidak ditemukan.
    ValueError
        Jika kolom ``Tanggal`` atau kolom wajib tidak ada.
    """

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File data tidak ditemukan: {path}")

    df = pd.read_csv(path, index_col="Tanggal", parse_dates=True)
    df = df.sort_index()

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan: {missing}")

    return df


def clean_raw(
    df: pd.DataFrame,
    sentinels: tuple = (8888, 9999),
) -> pd.DataFrame:
    """Mengganti kode sentinel menjadi NaN dan membuang kolom yang tidak dipakai.

    Kode 8888 dan 9999 adalah penanda "data tidak terukur" / "tidak ada
    data" pada dataset asli. Nilai tersebut tidak boleh tersisa sebagai
    angka karena akan mendistorsi rata-rata dan regresi.

    Parameters
    ----------
    df:
        Data mentah hasil :func:`load_raw`.
    sentinels:
        Nilai yang dianggap bukan pengukuran.

    Returns
    -------
    pandas.DataFrame
        Salinan data dengan sentinel menjadi NaN dan kolom ``ddd_car``
        dibuang karena tidak dipakai dalam model.
    """

    clean = df.copy()
    clean = clean.replace(list(sentinels), float("nan"))
    clean = clean.drop(columns=["ddd_car"], errors="ignore")
    return clean
