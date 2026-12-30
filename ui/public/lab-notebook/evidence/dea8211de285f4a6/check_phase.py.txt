import numpy as np
from phase_review import aggregate, anomalous


def test_single_group_and_missing():
    y = np.array([10.0, 10.0, 30.0, 10.0, 10.0, 20.0, 20.0, 10.0, np.nan, 20.0, 10.0])
    assert np.flatnonzero(anomalous(y, 0.1, 1)[0]).tolist() == [2]
    assert np.flatnonzero(anomalous(y, 0.1, 4)[0]).tolist() == [2, 5, 6]


def test_sustained_shifts_retained():
    y = np.r_[np.ones(10) * 5, np.ones(10) * 15, np.ones(10) * 5]
    assert not anomalous(y, 0.1, 4)[0].any()


def test_phase_intersection():
    y = np.arange(12, dtype=float)
    y[3] = np.nan
    z = aggregate(y, np.ones(12), np.ones(12))
    assert z["all"]["n"] == 11
    assert z["phases"]["available"]["15"]["n"] == 3
    for r in z["phases"]["complete"].values():
        assert r["n"] == 2
