"""The engine's parcel physics through fdmr_py (#127): the steps the river
tracer takes, callable from Python so checks such as the Rhine dye clouds
(tools/validation/rhine_dye/simulate.py) test the engine itself."""
import math

import pytest

fdmr_py = pytest.importorskip("fdmr_py")


def test_constants_are_the_engines():
    assert fdmr_py.DEAD_ZONE_EXCHANGE == 1.0e-5
    assert fdmr_py.shear_profile_c() == pytest.approx((0.011 * 472.5 * 0.23) ** 0.5)


def test_one_step_by_the_shear_stays_within_the_banks_and_repeats_by_seed():
    def walk(seed):
        rng = fdmr_py.Rng(seed)
        x, lat = 0.0, 0.0
        for _ in range(500):
            x, lat = fdmr_py.step_shear(x, lat, 0.5, fdmr_py.shear_profile_c(), 0.05, 50.0, 60.0, rng)
            assert -1.0 <= lat <= 1.0
        return x, lat

    assert walk(3) == walk(3)
    assert walk(3) != walk(4)
    # Mid-channel water runs at U (1 + c/3): one step from the centre with no mixing.
    x, lat = fdmr_py.step_shear(0.0, 0.0, 1.0, 1.0, 0.0, 50.0, 10.0, fdmr_py.Rng(1))
    assert x == pytest.approx(10.0 * (1 + 1 / 3)) and lat == 0.0


def test_dead_zone_switch_rates():
    rng = fdmr_py.Rng(11)
    n, dt, beta = 20_000, 3600.0, 0.25
    taken_in = sum(fdmr_py.dead_zone_switch(False, beta, dt, rng) for _ in range(n)) / n
    let_out = sum(not fdmr_py.dead_zone_switch(True, beta, dt, rng) for _ in range(n)) / n
    a = fdmr_py.DEAD_ZONE_EXCHANGE
    # Exact solution of dS/dt=a(1-S)-aS/beta, including returns within dt.
    relaxed = -math.expm1(-a * (1 + 1 / beta) * dt)
    assert taken_in == pytest.approx(beta / (1 + beta) * relaxed, abs=0.005)
    assert let_out == pytest.approx(1 / (1 + beta) * relaxed, abs=0.01)


def test_move_in_reach_and_arrivals():
    across = [-1 + 2 * (i + 0.5) / 100 for i in range(100)]  # evenly across: the mean speed is U
    x, lat, stored = fdmr_py.move_in_reach([0.0] * 100, across, [False] * 100,
                                           1.0, 100.0, 0.5, 0.0, 60.0, 100, 5)
    assert len(x) == 100 and not any(stored) and all(-1 <= v <= 1 for v in lat)
    assert sum(x) / 100 == pytest.approx(6000.0, rel=0.05)
    with pytest.raises(ValueError):
        fdmr_py.move_in_reach([0.0], [0.0, 0.0], [False], 1.0, 100.0, 0.5, 0.0, 60.0, 1, 5)
    # Storage delays a cloud's mean arrival by beta: in the flow for L/U, a parcel is taken
    # in a L/U times on average and held beta/a each time.
    free = fdmr_py.reach_arrivals([0.0] * 2000, 100_000.0, 1.0, 100.0, 0.5, 0.0, 60.0, 1e7, 2)
    held = fdmr_py.reach_arrivals([0.0] * 2000, 100_000.0, 1.0, 100.0, 0.5, 0.25, 60.0, 1e7, 2)
    assert sum(free) / 2000 == pytest.approx(100_000.0, rel=0.01)
    assert sum(held) / 2000 == pytest.approx(125_000.0, rel=0.02)
    # Not yet at the end by t_end: NaN.
    assert math.isnan(fdmr_py.reach_arrivals([0.0], 100_000.0, 1.0, 100.0, 0.5, 0.0, 60.0, 600.0, 2)[0])


def test_lateral_mixing_is_dengs_through_the_binding():
    # Deng et al. 2001 (ref:deng2001) eqs. 22-23: (0.145 + (U/u*)(W/d)^1.38 / 3520) d u*.
    u, w, d, us = 0.4, 60.0, 0.8, 0.06
    want = (0.145 + (u / us) * (w / d) ** 1.38 / 3520) * d * us
    assert fdmr_py.transverse_mixings([u], [w], [d], [us])[0] == pytest.approx(want, rel=1e-12)
    assert fdmr_py.DENG_STRAIGHT == 0.145
    # Wider for the same depth and speeds: more mixing across, so less shear spreading.
    assert fdmr_py.transverse_mixings([u], [2 * w], [d], [us])[0] > want
    with pytest.raises(ValueError):
        fdmr_py.transverse_mixings([u], [w, w], [d], [us])
