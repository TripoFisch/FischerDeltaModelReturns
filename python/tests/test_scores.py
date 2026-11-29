"""The validation's measures (fdmr_runner.scores): bias, RMSE, correlation
and Kling-Gupta efficiency (ref:gupta2009), on cases worked by hand."""

import math

import pytest

from fdmr_runner.scores import scores


def test_a_perfect_fit():
    s = scores([1.0, 2.0, 3.0, 4.0], [1.0, 2.0, 3.0, 4.0])
    assert s["bias"] == 0 and s["rmse"] == 0 and s["r"] == 1 and s["kge"] == 1


def test_a_shift_and_a_stretch():
    o = [1.0, 2.0, 3.0, 4.0]
    s = scores([x + 1 for x in o], o)  # every value 1 high: beta 3.5 / 2.5
    assert s["bias"] == 1 and s["rmse"] == 1 and s["r"] == 1
    assert s["kge"] == pytest.approx(1 - (3.5 / 2.5 - 1), abs=1e-4)
    s = scores([2 * x - 2.5 for x in o], o)  # the same mean, twice the spread
    assert s["kge"] == pytest.approx(0.0, abs=1e-4)


def test_only_times_both_have_count():
    s = scores([1.0, float("nan"), 3.0, 5.0, 7.0], [1.0, 2.0, None if False else math.nan, 5.0, 7.0])
    assert s["n"] == 3 and s["rmse"] == 0
    assert scores([1.0], [1.0]) == {"n": 1}
