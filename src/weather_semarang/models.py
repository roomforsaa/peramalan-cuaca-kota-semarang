"""Model dan prediksi non-negatif."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge


def make_model(kind: str = "linear"):
    """Membuat estimator regresi sesuai jenis yang diminta.

    Parameters
    ----------
    kind:
        ``"linear"`` untuk regresi linear biasa atau ``"ridge"`` untuk
        ridge regression dengan alpha tetap 1,0.

    Returns
    -------
    sklearn.base.BaseEstimator
        Estimator yang belum dilatih.

    Raises
    ------
    ValueError
        Jika ``kind`` tidak dikenali.
    """

    if kind == "linear":
        return LinearRegression()
    if kind == "ridge":
        return Ridge(alpha=1.0)
    if kind == "naive":
        return DummyRegressor(strategy="mean")
    raise ValueError(f"Jenis model tidak dikenali: {kind!r}")


def fit_model(X: pd.DataFrame, y: pd.Series, kind: str = "linear"):
    """Melatih model regresi pada data fitur dan target."""

    model = make_model(kind)
    model.fit(X, y)
    return model


def predict_nonnegative(model, X: pd.DataFrame) -> np.ndarray:
    """Memprediksi lalu memotong nilai negatif menjadi nol.

    Curah hujan tidak mungkin negatif, sehingga prediksi negatif
    ditetapkan ke nol sebelum perhitungan metrik.
    """

    predictions = np.asarray(model.predict(X), dtype=float)
    return np.clip(predictions, 0.0, None)


def linear_formula(model, feature_names, digits: int = 5) -> str:
    """Mengubah koefisien model linear menjadi bentuk persamaan terbumi."""

    intercept = float(model.intercept_)
    coefficients = np.asarray(model.coef_, dtype=float)
    terms = [f"{intercept:.{digits}g}"]
    for name, coefficient in zip(feature_names, coefficients, strict=True):
        sign = "+" if coefficient >= 0 else "-"
        terms.append(f"{sign} {abs(coefficient):.{digits}g}{name}")
    return "Y = " + " ".join(terms)
