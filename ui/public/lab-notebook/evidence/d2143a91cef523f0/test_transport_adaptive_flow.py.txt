"""Transport integrates every accepted interval, including uneven subdivisions."""
from types import SimpleNamespace
import numpy as np
import pytest

from fdmr_plugins.transport import state


def synthetic(parts):
    net = SimpleNamespace(pools=[(None, ['inlet'])], flooded=[])
    run = SimpleNamespace(t0=0, steps=2, dt=4., theta=.6, initial=(None, None, [[0., 6.]]),
                          qext=np.array([[0., 0.], [10., 3.], [14., 7.]]))
    # Each final discharge returns to its initial value. A single outer blend
    # cannot capture the flood and ebb inside the divided interval.
    points = SimpleNamespace(q=[np.array([[10., 4.]]*3)], volume=np.array([[100.], [124.], [142.]]),
                             flow_parts=parts, blocks=[])
    e = np.array([[0., 6., 100.], [0., 6., 120.]])
    return state.from_solver(net, run, e, points, qext_pool=[-1, 0], dtype=np.float64)


PARTS = [(1., [12., 9.], [0., 7., 0.]), (1., [2., -6.], [0., 11., 0.]),
         (2., [10., 4.], [0., 6., 120.])]


def test_unequal_substeps_keep_end_flows_openings_and_external_sources_consistent():
    water = synthetic({2: PARTS})
    plain = synthetic({})
    for name in ('flow', 'qext', 'opening_flow', 'pool_volume', 'volume'):
        np.testing.assert_array_equal(getattr(water, name)[:2], getattr(plain, name)[:2])
    # Integrate the three intervals separately (1, 1 and 2 seconds).
    def expected(series):
        return sum(dt*(.4*a+.6*b) for dt,a,b in zip([1.,1.,2.],series,series[1:]))/4.

    assert water.flow[2,0] == pytest.approx([expected([10,12,2,10]), expected([4,9,-6,4])])
    assert water.opening_flow[2,0] == pytest.approx(expected([6,7,11,6]))
    assert water.qext[2,0] == pytest.approx(expected([10,11,12,14]))
    assert water.qext[2,1] == pytest.approx((4+5+2*7)/4)


def test_first_step_uses_initial_opening_and_held_first_forcing():
    water = synthetic({1: PARTS})
    assert water.qext[1] == pytest.approx([10,3])
    assert water.pool_volume[0,0] == pytest.approx(100-4*(water.opening_flow[1,0]+3))


@pytest.mark.parametrize('parts', [{2: PARTS[:2]}, {0: PARTS}, {3: PARTS},
                                   {2: [(-1., [1., 2.], []), (5., [2., 3.], [])]}])
def test_reject_incomplete_or_misplaced_intervals(parts):
    with pytest.raises(ValueError, match='divided step'):
        synthetic(parts)


def test_native_step_exposes_only_accepted_intervals_and_restore_discards_them():
    fdmr_py = pytest.importorskip("fdmr_py")
    if not hasattr(fdmr_py.SaintVenant, "flow_parts"):
        pytest.skip("rebuild native extension for accepted flow intervals")
    n = 5
    section = ([-6., 6.], [80., 80.], [80., 92.])
    reach = (0, 1, 4000., .03, [section]*n)
    initial = ([0., 0.], [([0.]*n, [0.]*n)], [])
    sv = fdmr_py.SaintVenant(2, [reach], [], [], [], initial, 300., 3, .6, 1.e-7,
                            [(1, [0., 0., 0.])], [(0, [0., 100., 100.])], [])
    # A tight Newton increment cap forces a rising pulse to use unequal steps.
    sv.set_solver_options(.001)
    assert sv.step([], []) == 1
    assert sv.flow_parts() == []
    sv.save()
    before = sv.points()[-1]
    count = sv.step([], [])
    rows = sv.flow_parts()
    assert count == len(rows) > 1 and len({dt for dt, _, _ in rows}) > 1
    assert sum(row[0] for row in rows) == pytest.approx(300.)
    assert rows[-1][1] == sv.end_flows()
    # Initial end flows are zero. The weighted integral must recover storage.
    _, q, _, _, _ = state._part_weights(rows, 300., .6)
    stored = sv.points()[-1] - before
    assert 300.*(q[0] - q[1]) == pytest.approx(stored, abs=1.e-5)
    whole = 300.*.6*(sv.end_flows()[0] - sv.end_flows()[1])
    assert abs(whole-stored) > 1.
    sv.restore()
    assert sv.flow_parts() == []
    assert sv.step([], []) == count
    assert sv.flow_parts() == rows


def test_pool_only_has_no_channel_endpoints():
    net = SimpleNamespace(pools=[(None, ['inlet'])], flooded=[])
    run = SimpleNamespace(t0=0, steps=1, dt=4., theta=.6, initial=(None, None, [[0., 6.]]), qext=None)
    parts = [(dt, [], e) for dt, _, e in PARTS]
    points = SimpleNamespace(q=[], volume=np.empty((2,0)), flow_parts={1:parts})
    w = state.from_solver(net, run, np.array([[0.,6.,120.]]), points)
    assert w.flow.shape == (2,0,2)
    assert w.opening_flow[1,0] == pytest.approx(.1*6 + .25*7 + .35*11 + .3*6)



def test_pool_uses_prepared_endpoints_across_consecutive_divided_steps():
    net = SimpleNamespace(pools=[(None, ['inlet'])], flooded=[])
    run = SimpleNamespace(t0=0, steps=3, dt=4., theta=.6, initial=(None, None, [[0., 6.]]),
                          qext=np.array([[0., 2.], [10., 7.], [14., 12.], [30., 22.]]), pool_qext_theta=.6)
    points = SimpleNamespace(q=[np.array([[10., 4.]]*4)], volume=np.array([[100.]]*4),
                             flow_parts={1: PARTS, 2: PARTS, 3: PARTS}, blocks=[])
    e = np.array([[0., 6., 120.]]*3)
    raw = run.qext.copy()
    w = state.from_solver(net, run, e, points, qext_pool=[-1, 0], dtype=np.float64)
    # The actual pump parameters are 5, 10 and 18. The first one is held.
    # Later steps interpolate to the ends of subintervals lasting 1, 1 and 2 seconds.
    expected = [2., 5., (6.25 + 7.5 + 2*10)/4, (12 + 14 + 2*18)/4]
    np.testing.assert_allclose(w.qext[:, 1], expected)
    np.testing.assert_array_equal(run.qext, raw)
