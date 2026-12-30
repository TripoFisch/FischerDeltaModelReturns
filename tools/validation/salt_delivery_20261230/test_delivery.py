"""Controls that catch lookahead, wrong sign, age handling and broken timing."""

import numpy as np
import pytest

from deliver import correct, prepare, project


def history():
    t = np.arange(-2784, 1) * 900
    values = np.full((len(t), 43), np.nan)
    values[:, 0] = 1000 + 350 * np.sin(t / 3600 * (2 * np.pi / 12.42))
    return dict(t=t, y=values)


@pytest.mark.parametrize("mode,q", [("hour", 4), ("six", 24)])
def test_unavailable_readings_cannot_affect_any_refit(mode, q):
    train = history()
    before, first = project(train, 0, 1344, mode)
    train["y"][-q:] = 100000.0
    after, second = project(train, 0, 1344, mode)
    assert first == second
    for name, y in before.items():
        np.testing.assert_array_equal(y, after[name])
    np.testing.assert_array_equal(after["t"], np.arange(1, 1345) * 900)
    assert (
        np.isfinite(after["mean"][:, 0]).all() and np.isnan(after["mean"][:, 1:]).all()
    )
    assert after["hold"][0, 0] == train["y"][-q - 1, 0]


def test_spike_targets_last_finite_and_leaves_history_intact():
    train = history()
    train["y"][-1, 0] = np.nan
    raw = train["y"].copy()
    _, y, _ = prepare(train, 0, 672, "spike")
    np.testing.assert_array_equal(train["y"], raw)
    assert y[-2, 0] == 1.3 * raw[-2, 0] and np.isnan(y[-1, 0])
    np.testing.assert_array_equal(raw[:-2], y[:-2])


def test_phase_uses_direction_and_cannot_extend_the_wave():
    f = np.arange(6.0, 25.0)
    m, p = correct(np.arange(3.0, 8.0), f)
    assert f[0] < p[0] < f[0] + 2
    assert f[0] < m[0] < f[0] + 2
    np.testing.assert_array_equal(correct(np.arange(7.0, 2.0, -1.0), f)[1], f)
    np.testing.assert_array_equal(correct(np.arange(1.0, 6.0), f)[1], f)
    assert p.max() == f.max()


def test_single_outlier_and_missing_samples():
    f = np.arange(6.0, 25.0)
    for z in (np.array([1, 2, 3, 4, 600]), np.array([1, 2, np.nan, np.nan, 20])):
        for v in correct(z, f):
            np.testing.assert_array_equal(v, f)
