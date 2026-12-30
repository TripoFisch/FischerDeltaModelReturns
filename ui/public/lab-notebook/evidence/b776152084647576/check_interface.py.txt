"""Conservation, return on ebb, extremal rates and sign of stratification."""

import math

import numpy as np
import pytest
from interface import Contact, balance, compete


def test_integral_including_dry_release_rate():
    np.testing.assert_allclose(compete(2.0, 1.0, 300.0, 0.0, 0.0), [3.0, 0.0, 0.0])
    for k in (1e-12, 1e-7, 1e-3, 1.0, 1e4):
        held, out, bed = compete(2.0, 1.0, 300.0, k, 2 * k)
        np.testing.assert_allclose(held + out + bed, 3.0, rtol=1e-14)
        np.testing.assert_allclose(bed, 2 * out)
        expected = 2 * math.exp(-900 * k) - math.expm1(-900 * k) / (900 * k)
        np.testing.assert_allclose(held, expected, rtol=1e-13)


def test_split_intervals_preserve_masses():
    a, x, y = compete(1.0, 5.0, 300.0, 0.004, 0.0007)
    b, c, d = compete(1.0, 2.5, 150.0, 0.004, 0.0007)
    e, f, g = compete(b, 2.5, 150.0, 0.004, 0.0007)
    np.testing.assert_allclose((a, x, y), (e, c + f, d + g), rtol=1.0e-14)


def pulse(mode, jump, q):
    model = Contact(mode, jump)
    out = []
    for i, flow in enumerate(q):
        out.append(
            model.step(flow, 1.0e6, 5.0e4, 1000.0, 300.0, 0.1, 0.0001, float(i == 0))
        )
    return model.cumulative, out


def test_deeper_richer_water_and_unstable_temperature():
    cold = pulse("thermal", 0.005, [500.0, -120.0])
    neutral = pulse("settling", 0.0, [500.0, -120.0])
    unstable = pulse("thermal", -0.005, [500.0, -120.0])
    assert cold[1][0] < neutral[1][0]
    assert neutral == unstable
    assert cold[0]["ebb_release"] == cold[1][1] > 0


def test_limited_stock_and_reentry_after_slack():
    c, flux = pulse("attached", 0.0, [0.0, 0.0, -3000.0])
    assert flux[:2] == [0.0, 0.0]
    assert c["grains"] > 0 and 0 < c["eroded"] < 1.0
    assert 0 < c["ebb_release"] <= 1.0
    np.testing.assert_allclose(c["held"] + c["grains"] + sum(flux), 1.0)


def test_external_budget_rejects_duplicate_load():
    a = {
        "suspended": 10.0,
        "bed": 2.0,
        "gross_in": 1.0,
        "gross_out": 2.0,
        "model_sea_export": 1.0,
    }
    x = {"held": 0.0, "grains": 0.0, "feed": 0.0}
    z = a | {"suspended": 11.0, "gross_out": 3.0, "model_sea_export": 2.0}
    y = x | {"grains": 0.5, "feed": 2.5}
    assert balance(a, z, x, y)["relative"] == 0
    with pytest.raises(ValueError):
        balance(a, z | {"gross_in": 3.5}, x, y)
    with pytest.raises(ValueError):
        compete(0.0, 1.0, 300.0, -1.0, 1.0)
