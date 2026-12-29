"""Checks for evidence and mass support, independent of any measured errors."""

import numpy as np
import pytest

from sample_risk import footprint, margin, ARMS
from tidal_gain import windows
from network_memory import matrix, kernel
from issue_water import rebalance


@pytest.mark.parametrize("shape,uncertain", sorted({v[:2] for v in ARMS.values()}))
def test_reverse_water_and_banks(shape, uncertain):
    # Uniform-volume reach. Mirror the sensor and reverse the sign of
    # flow and the order of its two ports. Coordinates should mirror too.
    q = np.column_stack([np.sin(np.arange(300) / 23)] * 2)
    v = np.full(301, 20000.0)
    n = 12
    for x in [0.0, 0.04, 0.6, 1.0]:
        a = footprint(x, q, v, n, shape, uncertain)
        b = footprint(1 - x, -q[:, ::-1], v, n, shape, uncertain)
        np.testing.assert_allclose(a, b[::-1], atol=1.0e-12)
        assert np.all((a >= 0) & (a <= 1))


def test_exited_parcels_do_not_return():
    # At the intermediate time all previous samples have left.
    # The return stroke also carries its entire sample off the upstream end.
    q = np.array([[1.0, 1.0], [-1.0, -1.0]])
    for shape, uncertain, _ in ARMS.values():
        weights = footprint(0.5, q, np.full(3, 150.0), 8, shape, uncertain)
        np.testing.assert_array_equal(weights, np.zeros(8))


def test_signal_guards():
    data = np.full(301, 30.0)
    model = np.full(301, 20.0)
    assert windows(data, model, "repeat", 9.0) == 5.0
    data[151:] = np.nan
    assert windows(data, model, "repeat", 9.0) == 0.0
    data[151:] = 12.0
    assert windows(data, model, "overlap", 9.0) == 0.0
    np.testing.assert_array_equal(
        margin(np.array([1.0, -3.0, -1.0, 7.0]), 4.0), [0.0, -1.0, 0.0, 5.0]
    )


def test_unmeasured_pool_and_blocked_direction():
    # 5 enters, 9 leaves. The missing 4 has no measured source.
    flow = np.array([[[5.0, 5.0], [9.0, 9.0]]])
    link = matrix([0, 1], [1, 2], flow)
    np.testing.assert_array_equal(link, [[0.0, 0.0], [5.0, 0.0]])
    vol = np.array([1.0e4, 1.0e4])
    gains = kernel(link, vol, [0, 1])
    assert 0.0 < gains[1, 0] < gains[0, 0]
    assert abs(gains[0, 1]) < 1.0e-14 and np.all(np.sum(gains, axis=1) <= 1.0)


def test_volume_weighted_rebalance():
    v = np.array([12.0, 23.0, 3.0])
    x = np.array([3.0, 5.0, 4.0])
    delta = rebalance(x, v, np.array([8.0, -70.0, 1.0]), 0.0, 8.0) - x
    assert np.max(abs(delta)) > 0 and np.all((x + delta >= 0) & (x + delta <= 8))
    assert abs(delta @ v) < 1.0e-10
