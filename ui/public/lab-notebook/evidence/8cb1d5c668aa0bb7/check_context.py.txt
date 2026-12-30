import numpy as np
from context_flow import WIDTH, branch_check, first, local, recent
from frontier import STEP, Panel
from warning_clock import choose


def sample(x):
    return Panel("open", "demo", "demo", 0, 0, x, np.arange(len(x)) * STEP)


def test_bounded_asof_availability():
    p = sample(np.arange(20.0))
    a = p.ready(None)
    a[5:] = 100 * STEP
    assert recent(p, a, [7 * STEP], [9 * STEP])[0] == 4.0
    assert np.isnan(recent(p, a, [8 * STEP + 1], [10 * STEP])[0])
    assert np.isnan(recent(p, a, [-1], [STEP])[0])
    assert recent(p, p.ready(None), [5 * STEP - 1], [9 * STEP])[0] == 4.0


def test_quiet_clock():
    m = np.array([1, 2, 2 + WIDTH, 4 + WIDTH * 2])
    assert first(m, m > 0).tolist() == [True, False, False, True]
    assert not first(m, m < 0).any()


def test_opposite_branches_are_not_a_net_shift():
    x = np.r_[np.zeros(24), np.full(10, 5.0)]
    a, b = sample(x), sample(-x)
    route = {"dist_m": {"a": 900.0, "b": 900.0}}
    z = branch_check(
        {"a": a, "b": b},
        route,
        None,
        np.array([27 * STEP]),
        np.array([27 * STEP]),
        np.array([10.0]),
    )
    assert z[0].all() and not z[1].any() and z[2].all()
    b.fetched[18:] = 100 * STEP
    assert not branch_check(
        {"a": a, "b": b},
        route,
        None,
        np.array([27 * STEP]),
        np.array([27 * STEP]),
        np.array([10.0]),
    ).any()


def test_delayed_observation_invisible():
    p = sample(np.r_[np.full(48, 15.0), np.full(10, 35.0)])
    k = 47
    assert local(p, choose(p), "three_hours")[2][k]
    p.fetched[32:37] = 100 * STEP
    assert not local(p, choose(p), "three_hours")[1][-10]
