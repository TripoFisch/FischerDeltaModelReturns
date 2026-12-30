"""Prelaunch evaluation must remain independent from the period it scores."""

import numpy as np
from pretest import outside, pretest, weights


def test_validation_slice_cannot_leak_back_into_fit():
    t = np.arange(-2112, 1) * 900
    y = 350.0 + np.sin(t / 7100.0) * 150.0
    first = pretest(t, y, 1344)
    y[-672:] = 1.0e10
    second = pretest(t, y, 1344)
    assert first is not None
    for a, b in zip(first, second, strict=True):
        np.testing.assert_array_equal(a, b)


def test_training_scores_can_disagree():
    old = np.full(672, 10.0)
    shifted = old + 2
    y = np.repeat([13.0, 10.5], 336)
    assert weights(y, old, shifted) == (1.0, 0.0, 0.875)
    assert weights(y * 0 + 10, old, shifted) == (0.0, 0.0, 0.0)
    y[:200] = np.nan
    assert weights(y, old, shifted) == (0.0, 0.0, 0.0)


def test_width_requires_agreement_and_support():
    x = np.arange(100.0)
    assert outside(np.tile(x * 2, 3), x)
    assert not outside(np.r_[x * 2, x * 2, x * 0.8], x)
    z = np.tile(x * 2, 3)
    z[:26] = np.nan
    assert not outside(z, x)
