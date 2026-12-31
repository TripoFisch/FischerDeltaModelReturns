"""Deterministic, offline kernel controls. The imported model is never run."""

from dataclasses import replace

import pytest

from lane_budget import Lane, Step, Support, readout, solve


@pytest.fixture
def step():
    return Step(
        dt=10.0,
        v0=200.0,
        v1=220.0,
        target=0.6,
        through=2.0,
        flow_share=0.5,
        capacity=3.0,
    )


def test_gate_rejects_incomplete_support():
    valid = Support("NAVD88 m", True, True, 5, (50, 100, 350))
    assert valid.reason() == ""
    for change in [
        {"datum": "unknown"},
        {"mapped": False},
        {"fine": False},
        {"sections": 7},
        {"stations": (50, 100, 351)},
        {"stations": (50, 100, 100)},
        {"stations": (50, 100, float("nan"))},
    ]:
        assert replace(valid, **change).reason()


def test_uniform_and_well_mixed_identity(step):
    for rule in ("sealed", "redistribute", "exchange"):
        initial = Lane.mixed(0.5, 200.0, 400.0)
        # Equal through-flow and volume fractions preserve the mean under any donor.
        s, _, _, errors = solve(initial, step, 400.0, 410.0, 900.0, rule)
        assert s.values(220.0) == pytest.approx((410.0, 410.0), rel=1e-12)
        assert max(errors) < 1e-12
        # Even very different flow fractions cannot create salt from uniform water.
        s, _, _, _ = solve(
            initial, replace(step, flow_share=0.12), 400.0, 400.0, 400.0, rule
        )
        assert s.values(220.0) == pytest.approx((400.0, 400.0), rel=1e-12)


def test_closed_and_zero_supply(step):
    a = Lane(0.5, 50000.0, 30000.0)
    trial = replace(step, capacity=0.0, flow_share=0.75)
    sealed = solve(a, trial, 400.0, 405.0, 475.0, "sealed")
    assert sealed == solve(a, trial, 400.0, 405.0, 475.0, "exchange")
    assert sealed == solve(a, trial, 400.0, 405.0, 475.0, "redistribute")
    mixed = Lane.mixed(0.5, 200.0, 400.0)
    s, sent, both, _ = solve(mixed, trial, 400.0, 405.0, None, "exchange")
    assert sent == both == 0.0
    assert s.values(220.0) == pytest.approx((405.0, 405.0))


def test_exchange_sign_and_donor(step):
    # Equal initial concentrations would conceal upwind sign mistakes.
    a = Lane(0.5, 50000.0, 30000.0)
    step = replace(step, v1=200.0, through=0.0, capacity=1.0)
    for goal, volume, load in ((0.8, -10.0, 53000.0), (0.2, 10.0, 45000.0)):
        s, sent, _, errors = solve(
            a, replace(step, target=goal), 400.0, 400.0, None, "redistribute"
        )
        assert sent == pytest.approx(volume)
        assert s.left_load == pytest.approx(load)
        assert s.left_load + s.right_load == pytest.approx(80000.0)
        assert max(errors) < 1e-12
    s, sent, both, _ = solve(
        a, replace(step, target=0.5), 400.0, 400.0, None, "exchange"
    )
    assert sent == 0.0 and both == 5.0
    assert 0 < s.values(200.0)[0] - s.values(200.0)[1] < 200.0


def test_orientation_reversal_and_readout(step):
    a = Lane.mixed(0.6, 200.0, 400.0)
    b = Lane.mixed(0.4, 200.0, 400.0)
    for rule in ("sealed", "redistribute", "exchange"):
        forward = replace(step, target=0.4, flow_share=0.75)
        reverse = replace(step, target=0.6, flow_share=0.25)
        l, q, _, _ = solve(a, forward, 400.0, 420.0, 700.0, rule)
        r, p, _, _ = solve(b, reverse, 400.0, 420.0, 700.0, rule)
        assert l.values(220.0) == pytest.approx(r.values(220.0)[::-1], rel=1e-12)
        assert p == pytest.approx(-q)
        lo, hi = l.values(220.0)
        assert lo > hi
        assert readout(420.0, lo, hi) == 420.0
        assert readout(420.0, lo, hi, "left") == lo
        assert readout(420.0, lo, hi, "right") == hi
        assert readout(420.0, lo, hi, "unconfirmed") == 420.0


def test_invalid_budget_fails_closed(step):
    s = Lane.mixed(0.5, 200.0, 400.0)
    for bad in (
        replace(step, v1=0.0),
        replace(step, capacity=-1.0),
        replace(step, target=1.0),
        replace(step, flow_share=float("nan")),
    ):
        with pytest.raises(ValueError):
            solve(s, bad, 400.0, 400.0, 400.0, "exchange")
    with pytest.raises(ValueError, match="load mismatch"):
        solve(s, step, 401.0, 400.0, 400.0, "exchange")


def test_handoff_limits_and_orientation():
    from lane_handoff import route

    neutral = (0.0, 0.0, 0.0)
    assert route(5.0, 0.6, 8.0, 10.0, 2.0, "mixed") == neutral
    assert route(-5.0, 0.6, 8.0, 10.0, 2.0, "left_to_a") == neutral
    assert route(1.0, 0.6, 8.0, 0.0, 2.0, "left_to_a") == neutral
    for name in ("left_to_a", "right_to_a"):
        a, b, r = route(10.0, 0.6, 8.0, 10.0, 2.0, name)
        assert 10 * a + 2 * b == pytest.approx(0.0)
        assert 0 < r <= 5.0
        assert (a > 0) == (name == "left_to_a")
        assert a * b < 0


def test_synthetic_opening_and_bank_independence():
    import numpy as np

    from lane_forcing import Forcing, run
    from lane_profiles import curves

    table = {
        "stage": np.array([0.5, 2.5]),
        "fraction": np.array([0.45, 0.55]),
        "flow": np.array([0.5, 0.65]),
        "crests": np.array([1.5]),
        "dx": 10.0,
    }
    assert curves(table, [1.0, 1.5, 1.8])[2] == pytest.approx([0, 0, 3])
    with pytest.raises(ValueError, match="Unsupported stage"):
        curves(table, [2.501])
    n = 60
    f = Forcing(
        dt=60,
        count=n,
        storage=np.full(n + 1, 1000.0),
        level=np.linspace(1.1, 1.91, n + 1),
        tracers=np.full((2, n + 1), 200.0),
        through=np.full(n, 1.0),
        velocity=np.full(n, 0.02),
        incoming=np.full((2, n), 250.0),
        supply=np.full(n, 1.0),
        direction=np.ones(n),
    )
    mean, profile = run(f, table, "exchange")
    bank, profile2 = run(f, table, "exchange", side="left")
    assert mean["ec_readout_shift"] == 0
    assert bank["ec_readout_shift"] > 0
    assert np.array_equal(profile, profile2)
    assert mean["right_to_left_m3"] > 0 and mean["paired_m3_each_way"] > 0
    # The sealed limit remains exact with different lane transit times.
    low = replace(f, level=np.full(n + 1, 1.0))
    a = run(low, table, "exchange")[1]
    b = run(low, table, "sealed")[1]
    assert np.array_equal(a, b)
    assert not np.array_equal(a[:, :, 0], a[:, :, 1])


def test_frozen_case_outputs():
    import csv
    import json
    from pathlib import Path

    root = Path(__file__).parent
    info = json.loads((root / "result.json").read_bytes())
    assert info["max_budget_error"] < 1e-10 and info["flagged"] == 0
    assert info["support"]["213"]["disabled"] == "internal survey gap"
    assert info["support"]["106"]["disabled"] == "no fine terrain"
    assert all(r["observation"]["side"] is None for r in info["support"].values())
    assert abs(info["support"]["229"]["observation"]["at_m"] - 398.38) < 0.1
    with (root / "junction.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 15
    assert {r["supported"] for r in rows} == {"49"}
    assert all(float(r["ec_balance_error"]) < 1e-10 for r in rows)
    assert all(
        float(r["ec_144_all_max_abs"]) == 0 for r in rows if r["orientation"] == "mixed"
    )
    with (root / "runs.csv").open(encoding="utf-8") as f:
        trials = list(csv.DictReader(f))
    assert len(trials) == 45
    assert all(float(r["ec_readout_shift"]) == 0 for r in trials)
