"""Konfigurasi default proyek peramalan curah hujan."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    """Parameter dan jalur yang digunakan eksperimen."""

    data_path: Path = Path("data/raw/weather_semarang.csv")
    output_dir: Path = Path("results")
    target: str = "RR"
    sentinels: tuple = (8888, 9999)

    # Kolom yang dipakai model awal (delapan variabel di notebook asli).
    base_features: tuple = (
        "Tn",
        "Tx",
        "Tavg",
        "RH_avg",
        "RR",
        "ff_x",
        "ddd_x",
        "ff_avg",
    )

    # Kolom yang dipakai model penyempurnaan (lima variabel saat ini
    # ditambah lag satu hari masing-masing).
    model_features: tuple = ("Tx", "Tavg", "RH_avg", "RR", "ddd_x")

    # Backtest jendela memperluas: pelatihan awal 6 tahun, langkah 90 hari.
    initial_train_rows: int = 365 * 6
    step_rows: int = 90

    # Ambang heuristik potensi banjir dari notebook asli. Nilai ini
    # bukan ambang yang telah dikalibrasi dengan data kejadian banjir.
    flood_threshold_mm: float = 46.0

    random_state: int = 42
