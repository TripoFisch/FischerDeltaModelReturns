import numpy as np
import pytest

from delivery_phase import available, variants


@pytest.mark.parametrize("mode,q", [("hour", 4), ("six", 24)])
def test_hidden_readings_leave_every_curve_unchanged(mode, q):
    y = (200 + 30 * np.cos(np.arange(673) / 8.0))[:, None]
    raw = (200 + 15 * np.cos(np.arange(336) / 8.0))[:, None]
    first = variants(available(y, mode), raw)
    y[-q:] = 999999
    second = variants(available(y, mode), raw)
    for key in first:
        np.testing.assert_array_equal(first[key], second[key])


def test_actual_gap_plus_delay_can_disable_update():
    y = np.full((673, 1), 20.0)
    raw = np.full((226, 1), 10.0)
    assert variants(available(y, "six"), raw)["uniform"][0, 0] > 19
    y[-26:-24] = np.nan
    for field in variants(available(y, "six"), raw).values():
        np.testing.assert_array_equal(field, raw)


def test_fault_affects_only_one_finite_sample_per_site():
    y = np.array([[3.0, 4.0, np.nan], [5.0, np.nan, np.nan]])
    np.testing.assert_allclose(
        available(y, "spike"), [[3.0, 5.2, np.nan], [6.5, np.nan, np.nan]]
    )
    assert y[1, 0] == 5.0 and y[0, 1] == 4.0


def test_reduction_acts_on_shape_only():
    wave = np.sin(np.arange(100) * np.pi / 25)
    y = 200 + np.tile(wave, 6)[:, None] * 50
    raw = 220 + np.tile(wave, 3)[:, None] * 20
    y[-10:] = np.nan
    z = variants(y, raw)
    np.testing.assert_allclose(
        z["coverage"] - z["uniform"],
        0.81 * (z["continuous"] - z["uniform"]),
        atol=1.0e-10,
    )
    assert np.ptp(z["continuous"] - z["uniform"]) > 5.0
