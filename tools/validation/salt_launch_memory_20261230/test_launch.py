import numpy as np
import pytest

from launch import launch, TIDE, trimmed_mean


def test_disjoint_missing_data_and_age():
    a = np.full(200, 100.)
    h = np.full(101, 120.)
    h[-2:] = np.nan
    out = launch(h, a, a, a)
    assert np.array_equal(out["offset"], a) and np.array_equal(out["blend"], a)
    assert out["trim"][0] > 100.
    h[:21] = np.nan
    assert np.array_equal(launch(h, a, a, a)["trim"], a)


def test_linear_signal_and_fading():
    a = np.arange(1., 201.)
    h = np.full(110, np.nan)
    h[-1] = 0.
    out = launch(h, a, a, a)
    assert np.array_equal(out["offset"], a)
    assert out["blend"][0] == pytest.approx(4 / TIDE)
    assert np.array_equal(out["blend"][12:], a[12:])
    h[-1], h[-2] = np.nan, 20.
    assert launch(h, a, a, a)["offset"][0] == pytest.approx(1 + 21*np.exp(-4 / TIDE))


def test_trim_discards_an_extreme():
    assert trimmed_mean(np.r_[1.e9, np.ones(99)]) == 1.
