"""Synthetic fork directions and ambiguity tests."""

import fork
import numpy as np


def test_exclusive_channel_bounds_and_depth_weighting():
    depth = np.array([2.0, 8.0, 10.0, 4.0])
    masks = {
        440: np.array([0, 1, 0, 0], bool),
        441: np.array([0, 0, 1, 0], bool),
        454: np.array([0, 0, 1, 1], bool),
    }
    a = fork.exclusive(depth, np.ones(4, bool), masks)
    np.testing.assert_allclose(a["area"]["only_454"], 4 / 24)
    np.testing.assert_allclose(a["area"]["any_454"], 14 / 24)
    assert a["conveyance"]["only_454"] < 4 / 24


def test_port_signs_and_slack():
    q = np.array(
        [
            [1.0, -4.0, 3.0, 4.0],
            [-3.0, 4.0, -1.0, -4.0],
            [3.0, -2.0, -1.0, -2.0],
            [0.0, 0.0, 0.0, 0.0],
        ]
    )
    share, mask = fork.proportions(q)
    np.testing.assert_allclose(share[:3], [0.75, 0.25, 0.25])
    assert np.isnan(share[3])
    assert all(
        mask[k].sum() == 1 for k in ("both_in", "both_out", "only_440", "opposed_ends")
    )


def test_restrict_near_ties_and_clock_shift_at_endpoints():
    q = np.array([[51.0, -100.0, 49.0, 100.0], [40.0, -100.0, 60.0, 100.0]] * 60)
    values = np.array([[11.0, 21.0], [12.0, 21.0]] * 60)
    tests = fork.study(np.arange(len(q)), q, values)["tests"]
    assert tests["all_0_0.0"]["eligible"]
    assert tests["all_0_0.0"]["difference"]["mean"] == -1.0
    assert not tests["all_0_0.05"]["eligible"]
    assert not tests["all_-1_0.0"]["eligible"]
    assert not tests["all_1_0.0"]["eligible"]
