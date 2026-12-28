"""Tests use arbitrary source order and degC."""
import numpy as np
import pytest
from paired import HOUR as H, check


def signals():
    t = np.arange(-167, 1) * H
    a = np.column_stack((t, 20 + np.sin(t / (4*H)), t))
    b = a.copy()
    a[-4:, 1] = 10
    return a, b


def test_clocks():
    a, b = signals()
    result = check(a, b, 0, receipt=True)
    assert result.status == "sustained" and result.constant == (True, False)
    assert check(b, a, 0, receipt=True).constant == (False, True)
    a[-1, 2] = H
    assert check(a, b, 0, receipt=True).status == "unassessed"
    assert check(a, b, 0, receipt=False) == result
    a = np.vstack((a, [H, -1, H]))
    assert check(a, b, 0, receipt=False) == result


def test_physical_changes():
    a, b = signals()
    assert check(a, a, 0, receipt=True).status == "agree"
    b[-4:, 1] = 18
    assert check(a, b, 0, receipt=True).constant == (True, True)
    b[-2, 1] = 5
    assert check(a, b, 0, receipt=True).status == "disagree"


def test_gaps():
    a, b = signals()
    assert check(a, b[:-1], 0, receipt=True).status == "unassessed"
    assert check(a, b, 3*H, receipt=True).status == "unassessed"
    assert check(a, np.delete(b, -2, axis=0), 0, receipt=True).status == "disagree"
    with pytest.raises(ValueError):
        check(np.vstack((a, a[-1])), b, 0, receipt=True)
