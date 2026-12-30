import numpy as np
from inventory import moments, neighbours, peak_inventory


def test_old_support():
    y = np.array([1.0, 5.0, 10.0, 15.0, np.nan])
    x = np.arange(1.0, 11.0)
    a, b, n, med, small = neighbours(y, x, x + 1)
    np.testing.assert_array_equal(a, [False, True, True, False, False])
    np.testing.assert_array_equal(b, [False, False, False, True, False])
    assert n[1] == 3 and n[2] == 3 and small[2] == 7
    assert not np.isfinite(med[3])
    assert not neighbours(y, x[:9], x[:9])[0].any()


def test_both_signs_and_gap():
    z = np.array([4.0, 2.0, 1e5])
    q = np.array([2.0, -3.0, np.nan])
    v = moments(z, np.ones(3), q, np.ones(3, dtype=bool))
    assert v["n"] == 2
    assert np.isclose(v["gross_difference_kg"], 8.1)
    assert np.isclose(v["signed_difference_kg"], 2.7)


def test_instantaneous_peak():
    tr = np.ones((9, 5))
    a = np.array([3.0, 4.0, 20.0])
    m = peak_inventory(
        a,
        np.ones(3),
        np.array([5000.0, 2000.0, 9000.0]),
        tr,
        np.array([True, True, False]),
    )
    assert m["additional_kg"] == 10.0 and m["episode_erosion_kg"] == 6.0
    assert m["above_bed"] and not m["tenth_above_bed"]
