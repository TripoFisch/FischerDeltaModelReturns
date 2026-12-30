"""Isolate the forecast step, the per-site metrics and the time guard."""
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from shape_model import background, forecasts, transfer
from score_shape import bands, summarize
from freeze_shape import content


def test_missing_and_edges():
    x = np.full(200, 2.)
    x[:19] = np.nan
    assert np.all(background(x) == 2.)
    x[19] = np.nan
    assert np.isnan(background(x)[0]) and background(x)[60] == 2.
    x[:] = np.nan
    c = np.full(1344, 18.)
    for row in forecasts(x, c, c, c).values():
        np.testing.assert_allclose(row, c)


def test_rank_transport_preserves_first_two_moments_before_blending():
    x = np.r_[np.arange(100), np.arange(100)]
    prev = np.arange(200.)**2
    y = transfer(x, prev)
    np.testing.assert_allclose(y[:100], y[100:])
    assert y.mean() == pytest.approx(x.mean())
    assert y.std() == pytest.approx(x.std())
    assert np.all(np.diff(y[:100]) >= 0.)
    np.testing.assert_allclose(transfer(x, np.ones(31)), x)


def test_pure_offset_uses_one_tide():
    q = np.full(1344, 70.)
    h = np.full(1500, 100.)
    r = forecasts(h, q, q, q)
    assert r["relax"][99] == pytest.approx(70 + 30 / np.e)
    assert r["relax"][0] > r["relax"][-1] > 70
    np.testing.assert_allclose(r["shape"], q)


def test_last_day_and_inner_week():
    assert bands("actual", 1328)["day14"] == (1248, 1328)
    assert bands("week", 672)["day07"] == (576, 672)
    assert "day08" not in bands("week", 672)


def test_equal_weight_and_digest():
    z = np.ones((7, 2))
    rows = [("a", "x", 24, z), ("b", "x", 96, z * 5.)]
    assert summarize(rows)["mean"]["rmse"] == 3.
    assert content({"a": z}) != content({"a": z + .001})


def test_forecast_phase_refuses_measurement_archives():
    code = "from freeze_shape import admit; admit([])"
    subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).parent, check=True)
