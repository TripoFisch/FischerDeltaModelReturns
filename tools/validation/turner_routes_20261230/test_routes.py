"""Limit, symmetry, passivity and mass checks independent of station data."""
import numpy as np
import pytest

from reach_storage import distributed, dynamic, solve


def graph():
    return dict(start=np.array([0, 1]), end=np.array([1, 2]),
                boundary=np.array([True, False, True]), fractions=np.array([.25, .75]),
                length=np.array([800., 1200.]), width=np.array([80., 100.]),
                area=np.array([320., 470.]), n=np.array([.018, .026]),
                perimeter=np.array([89., 112.]), abs_flow=np.array([40., 55.]))


def test_uniform_and_antisymmetric_storage():
    np.testing.assert_allclose(distributed(60., .1, .1, 0.), [3., 3.])
    np.testing.assert_allclose(distributed(60., 0., 0., .1), [-1., 1.])
    a, b = distributed(60., .03, -.08, .5)
    c, d = distributed(60., -.08, .03, -.5)
    np.testing.assert_allclose([a, b], [d, c])
    np.testing.assert_allclose(a + b, 30 * (.03 - .08))


def test_fill_power_and_no_artificial_steady_head():
    assert dynamic(1e4, .1, .1, .1, 38., 38.) == (0., .1)
    for base in (-90., 90.):
        ds, z = dynamic(1e4, .002, .05, 0., base, -base)
        delta = 2 * base + ds
        np.testing.assert_allclose(.05 - z, .002 / 12 * delta)
        np.testing.assert_allclose(ds, 1e4 * z)
        assert (.05 - z) * delta > 0


@pytest.mark.parametrize("kind", ["distributed", "dynamic"])
@pytest.mark.parametrize("with_shear", [True, False])
def test_steady_then_reversed(kind, with_shear):
    t = np.arange(601)
    q = np.ones((len(t), 2)) * 50
    fill = np.full_like(q, 2.)
    slope = np.full_like(q, .12)
    x, meta = solve(graph(), q, [0, 1], fill, slope, kind, with_shear)
    assert not x.any() and meta["loss_GJ"] == 0
    q[65:] *= -1
    fill[35:] *= -1
    slope[25:] *= -1
    a, stats = solve(graph(), q, [0, 1], fill, slope, kind, with_shear)
    b, _ = solve(graph(), -q, [0, 1], -fill, -slope, kind, with_shear)
    np.testing.assert_allclose(a, -b, atol=1e-9)
    # The response is asymptotic. At the original 300-step mark the
    # remaining flow can still exceed 1e-8. Verify continued decay.
    assert a.any() and np.max(abs(a[99])) < np.max(abs(a[30]))
    assert np.max(abs(a[-1])) < 1e-8
    assert stats["continuity"] < 1e-10 and stats["global_budget"] < 1e-10
    assert stats["loss_GJ"] >= 0 and stats["closure"] < 1e-10


@pytest.mark.parametrize("kind", ["distributed", "dynamic"])
def test_disabled_matches_original_port_storage(kind):
    t = np.arange(301)
    q = np.column_stack([np.sin(t / 3), np.cos(t / 8)]) * 20.
    shift = 0.002 * q
    old, _ = solve(graph(), q, [0, 1], q, shift, "lumped", True)
    new, _ = solve(graph(), q, [0, 1], q, shift, kind, True, allowed=[False, False])
    np.testing.assert_allclose(old, new, atol=1e-10)
