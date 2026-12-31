import math

import pytest
from margin import DAY, assess


def test_reused_readings_cannot_be_perturbed_twice():
    r = assess([(1, 1, 30, 5, 3.0, 2.0), (2, 1, 30, 7, 1.0, 2.0)])
    assert r["offset"] is r["adverse"] is None
    assert r["stable"] == 0 and r["reading_checks"] == 0 and r["singletons"] == 2


def test_each_time_uses_one_perturbation():
    r = assess([(1, 1, 30, 5, 3.0, 2.0), (2, 1, 31, 7, 1.0, 2.0)])
    assert r["offset"] is None and r["adverse"] == 0.5
    assert r["reading_flips"] == 1


def test_negative_offset_and_day_level():
    r = assess([(1, 1, 30, 5, -3.0, -2.0), (1, 1, 31, 5, -5.0, -4.0)])
    assert r["offset"] == -3.5 and r["adverse"] == 3.5
    assert math.isclose(r["ours_level"], 16 / 17)
    assert r["ours_variation_rmse"] == 1


def test_weighting_can_flip_result():
    r = assess(
        [(1, 1, 30, 5, 2.0, 1.0), (2, 1, 30, 6, 2.0, 1.0), (1, 1, 31, 5, 0.0, 2.0)]
    )
    assert r["difference"] > 0 and r["equal"] < 0 and not r["stable"]


def test_stable_and_identical():
    for model, stable in ((2.0, 1), (1.0, 0)):
        r = assess([(1, 1, 30, 5, model, 1.0), (DAY, 1, DAY + 3, DAY, model, 1.0)])
        assert r["stable"] == stable
        assert r["offset"] == (1.5 if stable else 0.0)


def test_reject_early_and_nonfinite():
    with pytest.raises(ValueError):
        assess([(1, 1, 2, 5, 1.0, 2.0)])
    with pytest.raises(ValueError):
        assess([(1, 1, 8, 5, math.inf, 2.0)])


def test_report_singletons_without_claiming_variation():
    assert assess([(1, 1, 30, 5, 4.0, 1.0)])["ours_multi_level"] is None
    r = assess(
        [
            (1, 1, 30, 5, -3.0, -2.0),
            (1, 1, 31, 5, -5.0, -4.0),
            (1, 2, DAY + 4, 5, 70.0, 3.0),
        ]
    )
    assert r["singletons"] == 1 and math.isclose(r["ours_multi_level"], 16 / 17)
