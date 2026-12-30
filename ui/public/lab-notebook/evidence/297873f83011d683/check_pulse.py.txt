import numpy as np
from pulse_attribution import decompose, six_hour


def test_canceling_branches():
    x = np.array([[5.0, -5.0], [5.0, -5.0]])
    row = decompose(np.array([1.0, 1.0]), np.zeros(2), x)
    assert not row["total_gain_ss"]
    assert row["branch_gain_ss"] == [20.0, -20.0]


def test_signed_and_missing():
    y = np.array([np.nan, 10.0])
    q = decompose(y, np.full(2, 12.0), np.full((2, 3), 1.0))
    assert q["n"] == 1 and q["opposite"] and q["larger"]
    assert q["total_gain_ss"] == -21.0
    assert decompose(y[:1], np.zeros(1), np.zeros((1, 3))) == {"n": 0}


def test_minimum_block():
    q = np.ones(96)
    q[:7] = np.nan
    q[24:30] = np.nan
    assert six_hour(q) == [None, 1.0, 1.0, 1.0]
