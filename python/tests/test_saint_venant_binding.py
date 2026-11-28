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
        1, [], [pool], [], ([0.0], [], [[level, 0.0]]), dt, steps, steps, 0.5, 1e-10, stage, [], params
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
        fdmr_py.saint_venant_run(1, [], [], [], ([0.0, 1.0], [], []), 5.0, 1, 1, 0.5, 1e-6, [], [], [])
