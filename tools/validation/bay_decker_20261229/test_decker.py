"""Independent conservation, support, orientation and clock checks."""

import lanes
import numpy as np
import pytest

from arrival import orientation, sorted_rate, transfer
from decker_marsh import PERIOD_S, update
from evaluate import mask
from high_water import transect
from shoreline import remap
from transverse import Circulation, momentum


def test_pressure_sign_and_uniform_control():
    rho = np.array([[1000, 1001, 1002] * 2], float)
    h, drag = np.array([7.0]), np.array([0.03])
    pos = momentum(0, rho, h, 240.0, drag, 5.0)
    neg = momentum(0, rho[:, ::-1], h, 240.0, drag, 5.0)
    assert pos.min() > 0
    np.testing.assert_array_equal(neg, -pos)
    np.testing.assert_array_equal(momentum(0, rho * 0 + 1000, h, 240.0, drag, 5.0), 0.0)
    q = np.ones((1, 6)) * 15000
    values = np.ones((1, 6)) * 871.0
    params = [q, values, 240, 300, h, drag, np.array([0.03]), 300]
    np.testing.assert_allclose(Circulation("pressure")(*params), values, rtol=1e-13)
    params[1] = values * np.arange(1, 7)
    np.testing.assert_array_equal(
        Circulation("flat")(*params), lanes.circulation(*params)
    )


@pytest.mark.parametrize("mode", ["pressure", "stable", "straight"])
def test_density_ring_mass(mode):
    q = np.array([[1, 4, 2] * 2, [3, 4, 5] * 2], float) * 12000
    values = np.array([[3, 4, 6, 7, 2, 1], [9, 7, 2, 6, 7, 5]], float) * 500
    x = Circulation(mode)
    for _ in range(4):
        result = x(
            q,
            values,
            180,
            280,
            np.array([8, 9]),
            np.array([0.003, 0.03]),
            np.array([0.03, -0.03]),
            300,
        )
        np.testing.assert_allclose((result * q).sum(1), (values * q).sum(1), rtol=1e-12)
        assert result.min() >= values.min() and result.max() <= values.max()
        if mode == "stable":
            assert (result[:, 3:] >= result[:, :3] - 1e-10).all()
        values = result


@pytest.mark.parametrize(
    "q", [[10.0, -2.0], [-8.0, 3.0], [-4.0, -7.0], [1.0, 2.0], [0.0, 0.0]]
)
def test_pool(q):
    h = 300
    q = np.array(q)
    old = np.array([150.0, 425.0])
    node = np.array([170.0, 435.0])
    a = 1e5
    b = a + h * q.sum()
    before = a * old.mean()
    flux = h * (np.maximum(0, q) @ node + np.minimum(0, q) @ old)
    final = update(old, q, a, b, node, h, False)
    damped = update(old, q, a, b, node, h, True)
    np.testing.assert_allclose((damped.mean() * b, final.mean() * b), before + flux)
    np.testing.assert_allclose(np.diff(damped), np.diff(final) * np.exp(-h / PERIOD_S))
    assert min(final.min(), damped.min()) > 0
    np.testing.assert_allclose(update(node * 0 + 2, q, a, b, node * 0 + 2, h, False), 2)


def test_geographic_orientation_and_conservative_allocation():
    sides = orientation()["left_m"]
    assert sides[434] > 0 > sides[433]
    rng = np.random.default_rng(8391)
    for groups in (np.array([0, 1, 2, 0, 1, 2]), np.array([0, 0, 0, 1, 1, 1])):
        for _ in range(100):
            draw = np.maximum(0, rng.standard_normal(6) * 100)
            q = rng.uniform(0, 100, 2)
            x = rng.uniform(50, 4200, 2)
            supply = q.sum() + 25
            alpha = q[0] / q.sum()
            rate = sorted_rate(draw, alpha, groups)
            assert (rate <= draw).all() and (rate >= 0).all()
            np.testing.assert_allclose(rate.sum(), alpha * draw.sum(), atol=1e-10)
            delta = transfer(draw, q, x, supply, groups)
            assert abs(delta.sum()) < 1e-7
            assert (draw * (q @ x / supply) + delta >= -1e-8).all()


def test_area_transfer_preserves_both_depths():
    old = np.array([0.125, 0.25, 0.125] * 2)
    new = np.array([0.18, 0.20, 0.12] * 2)
    v = old * np.array([[1400.0], [2100.0]])
    x = np.array([[50, 400, 420, 300, 260, 400], [40, 40, 40, 90, 90, 90]], float)
    after, y, err = remap(v, x, old, new)
    np.testing.assert_allclose(after.sum(1), v.sum(1))
    np.testing.assert_allclose(y[1], x[1])
    for s in (slice(None, 3), slice(3, None)):
        np.testing.assert_allclose((after * y)[:, s].sum(1), (v * x)[:, s].sum(1))
    assert err < 1e-12 and y.min() >= x.min() - 1e-10


def test_closed_crossing_and_levee():
    d = np.arange(-5, 6) * 5
    bed = np.array([-6, -6, 4, 0, -1, -1, -1, 0, 4, -3, -2])
    assert transect(bed, d, 1, 50)[0] == 25
    assert transect(bed, d, 5, 50) is None
    fixed = transect(bed, d, 1, 50, True)
    np.testing.assert_allclose(transect(bed, d, 1, 50, fixed), transect(bed, d, 1, 50))


def test_midnight_assignment():
    t = np.datetime64("2026-10-19T07:00:00", "s").astype(int) + np.arange(105) * 900
    a = mask(t, "10-19", 7, "start")
    b = mask(t, "10-19", 7, "end")
    c = mask(t, "10-19", 8, "start")
    assert a.sum() == b.sum() == c.sum() == 96
    assert (a & b).sum() == 95 and (a & c).sum() == 92


def test_counterflow_routing():
    from counterflow import correct, increment

    q = np.array(
        [[1.0, -2.0], [2.0, 1.0], [0.0, 0.0], [-1.0, 0.0], [1.0, 1.0], [1.0, 0.0]]
    )
    delta = np.array([1.0, 2.0, 3.0])
    out = correct(q, delta)
    np.testing.assert_allclose(out.sum(0), q.sum(0))
    np.testing.assert_allclose(np.diff(out, axis=1), np.diff(q, axis=1))
    forward = increment(0.0, 0.002, 7.0, 0.6, 0.027, 300.0)
    backward = increment(0.0, -0.002, 7.0, -0.6, 0.027, 300.0)
    assert forward > 0 and abs(forward + backward) < 1e-14
    damped = increment(forward, 0.0, 7.0, 0.0, 0.027, 300.0)
    assert 0 < damped < forward
