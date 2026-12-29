"""Local physics, attribution, timing, and selection checks."""

import numpy as np
import pytest

from fronts import classify
from ledger import verify
from partition import advance
from score import PRIMARY, decide, measure
from validate import pair


@pytest.mark.parametrize("loop", [0, 1])
def test_partition_conserves_arbitrary_tracer(loop):
    rng = np.random.default_rng(27513)
    for _ in range(500):
        volume = 1000
        west = rng.uniform(0.2, 0.8)
        f = np.array([west, 1 - west])
        c, ci = rng.uniform(1, 2000, (2, 2))
        vi, vo = rng.uniform(0, 20, (2, 2))
        new = volume + sum(vi - vo)
        result, q, returned, cfl = advance(c, f, volume, new, vi, vo, ci * vi, loop)
        expected = c @ (f * volume - vo) + ci @ vi
        assert result @ (f * new) == pytest.approx(expected, rel=1e-12)
        assert (f[0] * volume + vi[0] - vo[0] - q) == pytest.approx(f[0] * new)
        assert min(*c, *ci) <= min(result) <= max(result) <= max(*c, *ci)
        assert cfl <= 1 and returned == pytest.approx(abs(q) * loop)


def test_uniform_stays_uniform_and_overdraw_stops():
    f = np.array([0.25, 0.75])
    vi = np.array([3.0, 8.0])
    vo = np.array([5.0, 4.0])
    c = np.full(2, 4.0)
    out, *_ = advance(c, f, 100, 102, vi, vo, c * vi, 1)
    np.testing.assert_allclose(out, c)
    with pytest.raises(AssertionError):
        advance(c, f, 100, 100, vi, vo * 15, c * vi)


def test_balance_and_flow_sign():
    q = np.array([[[3.0, 12.0, 2.0, 10.0]]])
    b = np.array([[10.0, 11.0, 82.0, 84.0, 0.0, 0.0]])
    assert verify(q, b)["relative_mass"] == 0
    b[0, 3] += 1
    with pytest.raises(AssertionError):
        verify(q, b)
    assert classify(
        np.array([1, -1, 1, -1, 0]), np.array([-1, 1, 1, -1, 1])
    ).tolist() == ["southbound", "northbound", "converge", "diverge", "other"]


def test_lead_and_regression_vetoes():
    def row(value):
        return {
            "eligible": True,
            "reference": measure(np.array([1.0])),
            "separate": measure(np.array([value])),
        }

    def make():
        return {
            k: {
                band: {name: row(0.8) for name in PRIMARY}
                for band in ("whole", "week2")
            }
            for k in range(4)
        }

    d = make()
    assert decide(d, "separate")["advance"]
    d[0]["whole"]["other"] = row(1.051)
    assert not decide(d, "separate")["advance"]
    d = make()
    d[0]["week2"][PRIMARY[0]]["eligible"] = False
    assert decide(d, "separate")["advance"]
    assert not pair({k: d[k] for k in (0, 1)}, "reference", "separate")["advance"]


def test_signed_memory_and_preissue_water():
    from memory import propagate

    q = np.array([[5.0, -5.0], [-5.0, 5.0]])
    salt = np.array([[-10.0, 0.0], [0.0, 20.0]])
    volume = np.full(3, 100.0)
    inc, total, draw = propagate(
        np.array([0.5, 0.5]), np.array([0, 1]), q, salt, volume
    )
    # Loss of the negative anomaly with water leaving the western opening
    # increases the integrated anomaly by one.
    np.testing.assert_allclose(inc, [-0.18, 0.40])
    assert total == pytest.approx(11.0)
    assert draw == pytest.approx(0.1)
    zero, amount, _ = propagate(
        np.array([1.0]), np.zeros(2, dtype=int), q, 0 * salt, volume
    )
    assert amount == 0 and not zero.any()


def test_native_estimate_checks_volume_and_signed_mass():
    from pool_start import estimate

    faces = np.array([[2.0, 0.0], [0.0, 2.0]])
    q = np.array([[1.0, -1.0], [-1.0, 1.0]])
    v = np.full(3, 10.0)
    inc = np.array([[-4.0, 0.0], [0.0, 8.0]])
    assert estimate(faces, inc, q, v, 1) == pytest.approx(2.2)
    assert estimate(faces, inc * 0, q, v, 1) == 0
    for bad in ([0, 10, 10], [1, 10, 10], [10, 10, np.nan], [10, 10]):
        with pytest.raises(ValueError):
            estimate(faces, inc, q, bad, 1)
    with pytest.raises(ValueError):
        estimate(faces * 0, inc, q, v, 1)


def test_native_no_future_data_or_boundary():
    from types import SimpleNamespace as Obj

    from pool_start import apply

    net = Obj(
        open_pool=np.array([0]),
        open_node=np.array([1]),
        is_boundary=np.array([False, False]),
        basins=[],
        end_node=np.array([0, 1]),
        end_cell=np.array([0, 1]),
        n=[2],
    )
    g = Obj(
        net=net,
        pool_names=["test"],
        dt=1,
        qext_pool=np.array([False]),
        qext_at=np.array([1]),
    )
    w = Obj(
        flow=np.full((4, 1, 2), 2.0),
        opening_flow=np.ones((4, 1)),
        pool_volume=np.arange(10, 14)[:, None],
        qext=np.full((4, 1), 2.0),
    )
    tr = Obj(cp=np.array([100.0]), vp=np.array([12.0]), added=0.0)
    for field in (w.flow, w.opening_flow, w.qext):
        field[3] = np.nan
    assert apply(g, w, tr, 2, "test", np.array([1.0, 4.0]), 2) == 4
    assert tr.added == 4 and tr.cp[0] == pytest.approx(100 + 4 / 12)
    net.is_boundary[1] = True
    with pytest.raises(ValueError):
        apply(g, w, tr, 2, "test", np.ones(2), 2)
    assert tr.added == 4
