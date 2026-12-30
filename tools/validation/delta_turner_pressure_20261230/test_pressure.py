"""Limits and symmetry controls for pressure available at the entrance."""

import numpy as np
from compare_cut import optimistic
from pressure import G, incoming, pressures


def test_outgoing_power_never_supplies_energy():
    q = np.array([[0.0, -4.0], [2.0, -10.0], [1.0, 3.0]])
    a = np.array([[1.0, 2.0], [2.0, 1.0], [1.0, 1.0]])
    np.testing.assert_allclose(incoming(q, a) * 2 * G, [0.0, 1.0, 7.0])


def test_crossflow_resets_at_reversal_and_slack():
    q = np.array(
        [
            [1.0, 0.0, 0.0, -1.0, 0.0],
            [1.0, 0.0, 0.0, -1.0, 0.0],
            [-1.0, 0.0, 0.0, 1.0, 0.0],
            [-1.0, 0.0, 0.0, -1.0, 0.0],
        ]
    )
    p = pressures(q, np.ones_like(q), 300.0) * 2 * G
    np.testing.assert_allclose(p[:, 5], [1.0, 1.0, 1.0, 0.0])
    np.testing.assert_allclose(p[:, 7], [0.0, 1 - np.exp(-1.0), 1 - np.exp(-1.0), 0.0])
    np.testing.assert_allclose(p[:, 6], -p[:, 5])
    np.testing.assert_allclose(p[:, 8], -p[:, 7])


def test_oracle_interval_limits():
    a = optimistic(
        np.array([[-2.0, -1.0], [2.0, 4.0], [-3.0, 3.0], [1.0, 1.0]]),
        np.array([1.0, 3.0, -1.0, np.nan]),
    )
    assert (a["n"], a["outside"], a["impossible"]) == (3, 1, 1)
    assert np.isclose(a["rmse"], np.sqrt(4 / 3))
    assert np.isclose(a["minimum_gross"], 0.6)
    assert np.isclose(a["maximum_gross"], 1.8)
