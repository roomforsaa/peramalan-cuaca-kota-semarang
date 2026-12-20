"""Uji heuristik potensi banjir."""

import pytest

from weather_semarang.evaluation import flood_risk_percent, flood_warning


def test_flood_risk_linear_interpolation():
    assert flood_risk_percent(23.0, 46.0) == pytest.approx(50.0)
    assert flood_risk_percent(46.0, 46.0) == pytest.approx(100.0)


def test_flood_risk_clips_to_valid_range():
    assert flood_risk_percent(-5.0, 46.0) == 0.0
    assert flood_risk_percent(200.0, 46.0) == 100.0


def test_flood_warning_labels():
    assert flood_warning(10.0, 46.0) == "tidak berpotensi banjir"
    assert flood_warning(30.0, 46.0) == "berpotensi terdapat genangan/selokan meluap"
    assert flood_warning(40.0, 46.0) == "berpotensi banjir"


def test_flood_risk_rejects_non_positive_threshold():
    with pytest.raises(ValueError):
        flood_risk_percent(10.0, 0.0)
