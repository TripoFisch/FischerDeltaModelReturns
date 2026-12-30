"""Edge, transition and sign checks for the same-ebb comparison."""

import ebb
import numpy as np


def test_drop_censored_intervals_and_preserve_middle_tide():
    assert ebb.ebbs([True, True, False, True, True, False, True]) == [(3, 5)]


def test_direction_and_midpoint_gaps():
    for k in (1, -1):
        ids = k * np.array([-1, -1, 1, 1])
        diff = np.where(ids == 1, 4.0, 10.0)
        label = "to454" if k == 1 else "to440"
        assert ebb.switches(ids, diff) == {label: -6.0}
        ids[2] = 0
        assert not ebb.switches(ids, diff)


def test_majority_requires_two_and_excludes_shift_beyond_ebb():
    observed = np.array([[0.0, k] for k in (1.0, 4.0, 4.0, 8.0, 8.0, 1.0)])
    share = np.array([0.5, 0.6, 0.6, 0.49, 0.49, 0.5])
    args = ([(1, 5)], share, np.ones(6, bool), observed)
    stats = ebb.compare(*args)
    assert stats["mud_gap"]["median"] == -4
    assert stats["later_fraction"]["median"] == -0.5
    for option in ({"band": 0.05}, {"shift": -1}, {"shift": 1}):
        assert ebb.compare(*args, **option)["mud_gap"]["n"] == 0
    observed[1] = np.nan
    assert ebb.compare(*args)["mud_gap"]["n"] == 0
