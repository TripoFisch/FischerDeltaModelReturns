"""Unit checks require no observations or archive access."""

import math

import numpy as np
import pytest

from tidal_shape import HOURS, TRIALS, W, block, operators, trailing


def test_delay_rotates_tide_and_leaves_ramp():
    ramp = 70 + 3 * HOURS
    x = ramp + 5 * np.cos(HOURS * W + 0.7)
    for name, shift in [("delay", -0.5), ("advance", 0.5)]:
        expected = ramp + 5 * np.cos((HOURS + shift) * W + 0.7)
        expected += x.mean() - expected.mean()
        np.testing.assert_allclose(operators(x)[name], expected, rtol=1e-12)


def test_response_at_tidal_scale():
    x = 100 + 7 * np.cos(HOURS * W)
    y = operators(x)

    def centered(z):
        return z - z.mean()

    np.testing.assert_allclose(
        centered(y["paths"]), 0.5 * (1 + math.cos(1)) * centered(x), atol=1e-10
    )
    expected = 7 * (0.75 * np.cos(HOURS * W) + 0.25 * np.sin(HOURS * W))
    np.testing.assert_allclose(centered(y["storage"]), centered(expected), atol=1e-10)


def test_bounds_and_daily_mean():
    for x in (
        np.array([1.0] * 24),
        np.arange(24.0) ** 2,
        np.array([0.0, 0.0, 0.0, 1.0] * 6),
        np.exp(HOURS / 5),
    ):
        y = operators(x)
        for candidate in y.values():
            assert candidate.min() >= 0
            assert math.isclose(candidate.mean(), x.mean(), rel_tol=1e-12)
        assert y["front"].min() >= min(x) and y["front"].max() <= max(x)
    # A bounded front must make a non-trivial change on a skewed curve.
    assert not np.allclose(y["front"], x)


def test_missing_duplicate_and_irregular_clocks_abstain():
    rows = [(1200 + 3600 * i, i + 1.0) for i in range(24)]
    assert block(rows[:-1]) == ("incomplete", {})
    assert block(rows + [rows[-1]]) == ("ambiguous", {})
    assert block(rows[:-1] + [(86400, 24.0)]) == ("irregular", {})
    status, values = block(rows[::-1])
    assert status == "hourly" and len(values) == 24
    assert all(len(v) == 1 + len(TRIALS) for v in values.values())


def test_bad_values_never_enter_the_fit():
    for bad in (-1.0, np.nan, np.inf):
        with pytest.raises(ValueError):
            operators([1.0] * 23 + [bad])


@pytest.mark.parametrize("n", [22, 23])
def test_trailing_uses_only_available_forecast_values(n):
    rows = [(1700 + 3600 * i, 2 + math.sin(i / 2.1)) for i in range(24 + n)]
    first, second = rows[:24], rows[24:]
    assert block(second) == ("incomplete", {})
    status, values = trailing(first, second)
    assert status == "trailing" and len(values) == n
    assert set(values) == {t for t, _ in second}
    y = np.array(list(values.values()))
    assert np.allclose(y.mean(axis=0), y[:, 0].mean())
    assert y.min() >= 0 and not np.allclose(y[:, 0], y[:, 1])
    assert trailing(first, second[:-2]) == ("incomplete", {})
    assert trailing(first, second[1:] + [(second[-1][0] + 3600, 1.0)]) == (
        "incomplete",
        {},
    )
    # These early values precede the last 24-hour block.
    assert trailing([(first[0][0], 30.0), *first[1:]], second) == (status, values)
