"""Station-forecast safeguards. No archive or solver required."""

from datetime import UTC, datetime

import numpy as np
import pytest
from anchor import anchor, sample_support, weights


def forecast(observed, delay=0):
    warm = np.linspace(1.0, 10.0, 100)
    return anchor(observed[:100], warm, np.arange(24, dtype=float), delay)


def test_future_or_delayed_observations_are_not_used():
    observed = np.linspace(1.0, 3.0, 124)
    for delay in (0, 8, 24):
        output, history = forecast(observed, delay)
        other = observed.copy()
        other[100 - delay :] = 1e8
        new, later = forecast(other, delay)
        assert history == later and history["age_min"] == 15 * delay
        for name, value in output.items():
            np.testing.assert_array_equal(value, new[name])
            assert np.min(value) >= 0
    with pytest.raises(ValueError):
        anchor(observed, np.zeros(100), np.arange(24), 0)


def test_gated_agreement_and_contradictions():
    observations = np.linspace(1.0, 4.0, 100)
    _, summary = forecast(observations)
    assert summary["slope"] == pytest.approx(1 / 3)
    observations[50:] = observations[50:][::-1]
    estimates, summary = forecast(observations)
    assert summary["slope"] == 0
    np.testing.assert_array_equal(estimates["gated"], estimates["median"])
    observations[:50] = np.nan
    _, sparse = forecast(observations)
    assert sparse["slope"] == 0
    assert forecast(np.full(100, np.nan)) == ({}, {"n": 0})


def test_scale_fallback_and_equal_station_weights():
    estimates, _ = anchor(np.arange(100.0), np.zeros(100), np.ones(7), 0)
    np.testing.assert_array_equal(estimates["scale"], estimates["median"])
    entries = [
        (site, {"n": n, "mae": v, "rmse": 2 * v})
        for site, n, v in [("a", 3, 1), ("a", 7, 3), ("b", 100, 6)]
    ]
    assert weights(entries) == {"n": 110, "mae": 4, "rmse": 8, "periods": 3}


def test_field_time_depth_and_unit_exclusions():
    issue = datetime(2026, 10, 18, 8, tzinfo=UTC).timestamp()
    spec = {"site": "HOL", "parameter": "turbidity_fnu"}
    rows = [
        {
            "cdec": 10.0,
            "lower": False,
            "unit": "FNU",
            "analyzed": "2026-07-19",
            "day": f"2026-06-{i + 1:02d}",
            "ssc": 11.0,
        }
        for i in range(10)
    ]
    values = sample_support({"11313431": rows}, spec, issue)
    assert values["days"] == 10 and values["ratios"]
    for bad in (
        {"analyzed": "2026-07-20"},
        {"lower": True},
        {"unit": "NTU"},
        {"analyzed": ""},
    ):
        data = rows[:-1] + [rows[-1] | bad]
        assert not sample_support({"11313431": data}, spec, issue)["ratios"]
