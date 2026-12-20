"""Uji model dan formulasi regresi."""

import numpy as np
import pandas as pd
import pytest

from weather_semarang.models import (
    fit_model,
    linear_formula,
    make_model,
    predict_nonnegative,
)


def test_linear_regression_matches_numpy_lstsq():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(80, 3))
    true_coefficients = np.array([1.5, -2.0, 0.5])
    y = X @ true_coefficients + 0.25 + rng.normal(scale=0.01, size=80)

    frame = pd.DataFrame(X, columns=["a", "b", "c"])
    model = fit_model(frame, pd.Series(y))

    design = np.column_stack([np.ones(80), X])
    coefficients, _, _, _ = np.linalg.lstsq(design, y, rcond=None)

    assert np.isclose(model.intercept_, coefficients[0])
    assert np.allclose(model.coef_, coefficients[1:])


def test_predict_nonnegative_clips_negative_values():
    model = make_model()
    model.fit(
        pd.DataFrame({"x": [1.0, 2.0, 3.0]}),
        pd.Series([-10.0, -20.0, -30.0]),
    )
    prediction = predict_nonnegative(model, pd.DataFrame({"x": [4.0]}))
    assert prediction[0] == 0.0


def test_linear_formula_includes_intercept_and_coefficients():
    model = fit_model(
        pd.DataFrame({"x": [1.0, 2.0, 3.0, 4.0]}),
        pd.Series([2.0, 4.0, 6.0, 8.0]),
    )
    formula = linear_formula(model, ["x"])
    assert formula.startswith("Y =")
    assert "x" in formula
    assert "+ 2x" in formula or "+2x" in formula


def test_make_model_rejects_unknown_kind():
    with pytest.raises(ValueError):
        make_model("forest")
