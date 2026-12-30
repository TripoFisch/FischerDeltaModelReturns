import numpy as np
from calibration_box import gain_amps, paired, stress


def test_anchor_and_target_move_together():
    g = gain_amps(4, 0.05, False)
    assert len(g) == 8 and np.array_equal(g[:, 0], g[:, 1])
    assert len(gain_amps(4, 0.05, True)) == 16


def test_scatter_equals_direct_and_common_gain():
    rows = np.array([[5.0, -2.0, -2.0, 1.0], [3.0, -5.0, 4.0, -2.0]])
    gains = np.array(
        [[1.0, 1.0, 1.0, 1.0], [1.1, 1.1, 1.1, 1.1], [0.95, 1.05, 0.95, 1.05]]
    )
    base, new = paired(rows.T @ rows, gains)
    assert np.allclose(base, np.sum((rows[:, :2] @ gains[:, :2].T) ** 2, axis=0))
    assert np.allclose(new, np.sum((rows @ gains.T) ** 2, axis=0))
    assert np.isclose((base - new)[1], 1.21 * (base - new)[0])


def test_full_initial_advantage_and_drift():
    x = np.array([[100.0, -101.0, 1.0]])
    y = x.T @ x
    assert stress(y, 1, False)["adverse"] == 0
    assert stress(y, 1, True)["adverse"] > 0
    assert stress(y, 1, True)["break_even"] < 0.01
