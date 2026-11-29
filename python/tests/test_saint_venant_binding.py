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
    z, q, e = fdmr_py.saint_venant_run(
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


def test_a_mismatched_start_is_refused():
    with pytest.raises(ValueError):
        fdmr_py.saint_venant_run(1, [], [], [], [], ([0.0, 1.0], [], []), 5.0, 1, 1, 0.5, 1e-6, [], [], [])


def test_a_flooded_basin_fills_through_its_breach_by_what_the_node_gives():
    # A 1 km square 2D basin, 2 m deep, on a node held 0.3 m above it: it fills
    # to the node's level, and the water it holds is what came through.
    n, dx = 10, 100.0
    block = (n, n, dx, [-2.0] * (n * n), [0.025] * (n * n), [(0, [(j * n, 0) for j in range(3, 7)])], (-1, -1), ([], [], []))
    steps = 72
    z, q, e = fdmr_py.saint_venant_run(
        1, [], [], [], [block], ([0.3], [], [[0.0]]), 300.0, steps, 1, 0.6, 1e-8, [(0, [0.3] * steps)], [], []
    )
    volume = e[-1][1]
    assert abs(volume - (2.3 * 1e6)) < 0.01 * 2.3e6
    # The breach's flow has settled, on average: the basin still sloshes
    # (2L / sqrt(gh) is about 450 s), so a single step's flow swings.
    assert abs(sum(r[0] for r in e[-12:]) / 12) < 5.0


def fill_basin(vegetation, steps=2):
    """A 1 km square 2D basin, 2 m deep, on a node held 0.3 m above it, for
    `steps` steps of 300 s (before the bare basin's first slosh peaks): the
    water it then holds above its start."""
    n, dx = 10, 100.0
    block = (n, n, dx, [-2.0] * (n * n), [0.025] * (n * n), [(0, [(j * n, 0) for j in range(3, 7)])], (-1, -1), vegetation)
    z, q, e = fdmr_py.saint_venant_run(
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
