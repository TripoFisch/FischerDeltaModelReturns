import numpy as np
from salt_edge import METHODS, adjust, apply, recent, same_step


def test_two_new_phases():
    assert same_step([-5, -3]) == -3
    assert same_step([1, 0, 1]) == 0
    assert same_step([1, -1]) == 0
    h = np.arange(31, dtype=float)
    assert recent(h) == (-9.5, -6, -6, -12.5)
    h[25:28] = np.nan
    assert recent(h)[3] == 0
    h[:3] = np.nan
    assert recent(h) is None


def test_no_late_changes_or_artificial_support():
    terms = (-10, -2, 0, 3)
    assert adjust(50, terms) == [0] * 4
    assert adjust(5, terms)[1] < -10
    r = {"targets": [0, 3600, 60 * 3600], "pub": 0, "forecast": {"issued": [4, 3, 5]}}
    assert apply(r, {}) == {m: [4, 3, 5] for m in METHODS}
    assert apply(r, {3600: adjust(1, terms)})["recent"] == [4, 0, 5]
