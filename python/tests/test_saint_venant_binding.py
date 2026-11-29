"""The Python binding to our own 1D network solver (fdmr_math::saint_venant,
#118): a pool drains through an orifice as the law says, and a prescribed
opening fills it by what it is given."""

import math

import pytest

fdmr_py = pytest.importorskip("fdmr_py")

G = 9.81


def run_pool(opening, params, steps, dt=5.0, level=1.0):
    pool = (([0.0, 1.0], [1e6, 1e6]), [opening], -1)
    stage = [(0, [0.0] * steps)]
    z, q, e, _ = fdmr_py.saint_venant_run(
        1, [], [pool], [], [], ([0.0], [], [[level, 0.0]]), dt, steps, steps, 0.5, 1e-10, stage, [], params
    )
    return e[-1][0]


def test_a_pool_drains_by_the_orifice_law_through_the_binding():
    level = run_pool((0, 50.0, 50.0, -1, []), [], 600)
    root = 1.0 - 50.0 * math.sqrt(2 * G) * 3000.0 / (2 * 1e6)
    assert abs(level - root * root) < 1e-3


def test_a_prescribed_opening_brings_exactly_its_flow():
    # 100 m3/s into a 1e6 m2 pool for 600 steps of 5 s, theta 0.5: the first
    # step brings half (the opening starts at no flow).
    level = run_pool((0, 0.0, 0.0, 0, []), [(0, 0, [100.0] * 600)], 600, level=0.0)
    assert abs(level - 100.0 * (3000.0 - 0.5 * 5.0) / 1e6) < 1e-9


def test_a_gate_stepped_from_python_passes_its_law_and_takes_its_settings_each_step():
    # A weir between two held levels (#120): its flow is DSM2's law; shut by
    # the step's parameters, it passes nothing.
    weir = (0, 10.0, 0.0, 9999.0, 1.0, 0.6, 0.6, 1.0, 1.0)
    held = [(0, [1.0, 1.0]), (1, [0.2, 0.2])]
    sv = fdmr_py.SaintVenant(2, [], [], [], [], ([1.0, 0.2], [], [[0.0, 0.0]]), 300.0, 2, 0.6, 1e-8,
                             held, [], [], [(0, 1, [weir], 0)])
    sv.step([], [])
    want = 0.6 * math.sqrt(2 * G) * 10.0 * 1.0 * math.sqrt(0.8)
    assert abs(sv.elements()[0] - want) < 1e-6 * want
    assert abs(fdmr_py.gate_device_flow(weir, 1.0, 0.2) - want) < 1e-9 * want
    shut = [1.0, 10.0, 0.0, 9999.0, 1.0, 0.6, 0.6, 0.0, 0.0]
    sv.step([(0, k, v) for k, v in enumerate(shut)], [])
    assert abs(sv.elements()[0]) < 1e-9
    with pytest.raises(ValueError):
        sv.step([], [])  # the run had two steps


def test_a_mismatched_start_is_refused():
    with pytest.raises(ValueError):
        fdmr_py.saint_venant_run(1, [], [], [], [], ([0.0, 1.0], [], []), 5.0, 1, 1, 0.5, 1e-6, [], [], [])


def test_a_flooded_basin_fills_through_its_breach_by_what_the_node_gives():
    # A 1 km square 2D basin, 2 m deep, on a node held 0.3 m above it: it fills
    # to the node's level, and the water it holds is what came through.
    n, dx = 10, 100.0
    block = (n, n, dx, [-2.0] * (n * n), [0.025] * (n * n), [(0, [(j * n, 0) for j in range(3, 7)], [])], (-1, -1), ([], [], []))
    steps = 72
    z, q, e, _ = fdmr_py.saint_venant_run(
        1, [], [], [], [block], ([0.3], [], [[0.0]]), 300.0, steps, 1, 0.6, 1e-8, [(0, [0.3] * steps)], [], []
    )
    volume = e[-1][1]
    assert abs(volume - (2.3 * 1e6)) < 0.01 * 2.3e6
    # The breach's flow has settled, on average: the basin still sloshes
    # (2L / sqrt(gh) is about 450 s), so a single step's flow swings.
    assert abs(sum(r[0] for r in e[-12:]) / 12) < 5.0


def test_each_channels_state_comes_back_with_points_and_its_water_follows_its_end_flows():
    # One rectangular channel, 50 m wide, a river in at one end, a tide at the
    # other: with points, the start and every step come back, each holding
    # the points' levels and flows, the two end areas and the water held,
    # which changes by the end flows weighted theta in time (#120).
    m, length, theta, dt, steps = 5, 4000.0, 0.6, 300.0, 24
    sec = ([-5.0, 5.0], [50.0, 50.0], [50.0, 70.0])
    chan = (0, 1, length, 0.03, [sec] * m)
    tide = [0.5 * math.sin(2 * math.pi * 300.0 * (i + 1) / 44_712.0) for i in range(steps)]
    z, q, e, p = fdmr_py.saint_venant_run(
        2, [chan], [], [], [], ([0.0, 0.0], [([0.0] * m, [20.0] * m)], []), dt, steps, 1, theta, 1e-10,
        [(1, tide)], [(0, [20.0] * steps)], [], points=True,
    )
    assert len(p) == steps + 1 and len(p[0]) == 2 * m + 3
    assert abs(p[0][-1] - length * 50.0 * 5.0) < 1e-6  # still water at 0 over a bed at -5
    for k in range(1, steps + 1):
        zs, qs, a_up, a_down, v = p[k][:m], p[k][m:2 * m], *p[k][2 * m:]
        assert abs(a_up - 50.0 * (zs[0] + 5.0)) < 1e-9 and abs(a_down - 50.0 * (zs[-1] + 5.0)) < 1e-9
        assert abs(qs[0] - q[k - 1][0]) < 1e-12 and abs(qs[-1] - q[k - 1][1]) < 1e-12
        old = p[k - 1][m:2 * m]
        through = theta * (qs[0] - qs[-1]) + (1 - theta) * (old[0] - old[-1])
        assert abs(v - p[k - 1][-1] - dt * through) < 1e-3
    _, _, _, none = fdmr_py.saint_venant_run(
        2, [chan], [], [], [], ([0.0, 0.0], [([0.0] * m, [20.0] * m)], []), dt, 2, 1, theta, 1e-10,
        [(1, tide)], [(0, [20.0] * steps)], [],
    )
    assert none == []


def test_a_stepped_run_gives_the_same_points_as_a_whole_run():
    # The same channel stepped from Python (#120, the shadow's tidefile):
    # its points after each step are the whole run's, to the last bit.
    m, length, theta, dt, steps = 5, 4000.0, 0.6, 300.0, 12
    sec = ([-5.0, 5.0], [50.0, 50.0], [50.0, 70.0])
    chan = (0, 1, length, 0.03, [sec] * m)
    tide = [0.5 * math.sin(2 * math.pi * 300.0 * (i + 1) / 44_712.0) for i in range(steps)]
    start = ([0.0, 0.0], [([0.0] * m, [20.0] * m)], [])
    _, _, _, p = fdmr_py.saint_venant_run(
        2, [chan], [], [], [], start, dt, steps, 1, theta, 1e-10, [(1, tide)], [(0, [20.0] * steps)], [], points=True,
    )
    sv = fdmr_py.SaintVenant(2, [chan], [], [], [], start, dt, steps, theta, 1e-10, [(1, tide)], [(0, [20.0] * steps)], [])
    got = [sv.points()]
    for _ in range(steps):
        sv.step([], [])
        got.append(sv.points())
    assert got == p

def fill_basin(vegetation, steps=2):
    """A 1 km square 2D basin, 2 m deep, on a node held 0.3 m above it, for
    `steps` steps of 300 s (before the bare basin's first slosh peaks): the
    water it then holds above its start."""
    n, dx = 10, 100.0
    block = (n, n, dx, [-2.0] * (n * n), [0.025] * (n * n), [(0, [(j * n, 0) for j in range(3, 7)], [])], (-1, -1), vegetation)
    z, q, e, _ = fdmr_py.saint_venant_run(
        1, [], [], [], [block], ([0.3], [], [[0.0]]), 300.0, steps, 1, 0.6, 1e-8, [(0, [0.3] * steps)], [], []
    )
    return e[-1][1] - 2.0 * 1e6


def test_a_weedy_basin_fills_more_slowly():
    # Drag at full cover over every cell slows the filling; a bad cover is refused.
    cells = 100
    bare = fill_basin(([], [], []))
    weedy = fill_basin(([0] * cells, [1.0] * cells, [("weed", 0.5)]))
    assert 0 < weedy < 0.9 * bare
    with pytest.raises(ValueError):
        fill_basin(([0] * cells, [1.0] * 3, [("weed", 0.5)]))
    with pytest.raises(ValueError):
        fill_basin(([1] * cells, [1.0] * cells, [("weed", 0.5)]))
