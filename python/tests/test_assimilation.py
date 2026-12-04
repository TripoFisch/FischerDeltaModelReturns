"""Starting the transport block's salt from the gauges (#192): optimal
interpolation along the channels (fdmr_plugins.transport.assimilate), through
the driver (fdmr_plugins.dsm2.qual_driver.run), and the region's side
(fdmr_runner.assimilation)."""

import math
import tomllib
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins.dsm2 import qual_driver
from fdmr_plugins.transport import Basin, Network, Transport, Water
from fdmr_plugins.transport import assimilate as oi
from fdmr_plugins.transport.state import State
from fdmr_runner import assimilation

ROOT = Path(__file__).resolve().parents[2]


def line(n=3, length=10_000.0, lam=0.0, cell=200.0, **kw):
    return Network(n + 1, list(range(n)), list(range(1, n + 1)), [length] * n, [lam] * n, cell_length=cell, **kw)


def test_distances_run_along_the_channels_and_through_a_pool():
    # A Y: 0 -> 1, then 1 -> 2 and 1 -> 3; a pool joined at node 3.
    net = Network(4, [0, 1, 1], [1, 2, 3], [10_000.0] * 3, [0.0] * 3, pools=1, openings=[(0, 3)], cell_length=1000.0)
    d = oi.along_channels(net, [(1, 5000.0), (2, 2000.0)])
    centre = (np.arange(10) + 0.5) * 1000.0
    assert np.allclose(d["cells"][0, net.first[2]: net.first[2] + 10], 5000.0 + centre)  # through the junction
    assert np.allclose(d["cells"][0, net.first[1]: net.first[1] + 10], np.abs(centre - 5000.0))  # along its own channel
    assert d["nodes"][0, 0] == pytest.approx(15_000.0)
    assert d["pools"][0, 0] == pytest.approx(15_000.0, abs=1e-3)  # at its opening
    assert d["points"][0, 1] == pytest.approx(7000.0) and d["points"][1, 0] == pytest.approx(7000.0)


def test_one_gauge_corrects_its_water_by_its_gain_and_less_further_along():
    net = line()
    tr = Transport(net, np.full(3, 1000.0 * 10_000), conc=1000.0)
    gain = oi.Gain(net, [("g", 1, 5000.0)], length=5000.0, ratio=0.25)
    m0 = tr.mass()
    added = oi.apply(tr, gain.increments(np.array([math.log(2.0)])))
    # 1 / (1 + r) of the innovation at the gauge, read between the cells' centres 100 m either side
    assert tr.at(1, 5000.0) == pytest.approx(1000.0 * 2 ** (0.8 * math.exp(-100 / 5000)), rel=1e-6)
    assert tr.at(1, 0.0) == pytest.approx(1000.0 * 2 ** (0.8 * math.exp(-1.0)), rel=3e-3)  # one length away
    assert added == pytest.approx(tr.mass() - m0) and tr.added == pytest.approx(added) and added > 0
    short = oi.Gain(net, [("g", 1, 5000.0)], length=2000.0, ratio=0.25)
    tr2 = Transport(net, np.full(3, 1000.0 * 10_000), conc=1000.0)
    oi.apply(tr2, short.increments(np.array([math.log(2.0)])))
    far = short.distance["cells"][0] > 3 * 2000.0
    assert far.sum() > 50 and (tr2.c[far] == 1000.0).all()  # beyond three lengths: untouched


def test_in_log_space_only_the_excess_over_the_base_is_scaled():
    net = line()
    tr = Transport(net, np.full(3, 1000.0 * 10_000), conc=1000.0)
    river = slice(net.first[2], net.first[2] + 10)
    tr.c[river] = 80.0  # river water below the base
    gain = oi.Gain(net, [("g", 0, 1000.0)], length=50_000.0, ratio=1e-9)
    assert oi.innovation(1000.0, 1900.0, base=100.0) == pytest.approx(math.log(2.0))
    oi.apply(tr, gain.increments(np.array([math.log(2.0)])), base=100.0)
    assert (tr.c[river] == 80.0).all()
    assert tr.at(0, 1000.0) == pytest.approx(100.0 + 900.0 * 2.0, rel=2e-3)


def test_close_gauges_share_their_correction_and_a_fresh_cell_stays_fresh():
    net = line()
    tr = Transport(net, np.full(3, 1000.0 * 10_000), conc=1000.0)
    tr.c[0] = 0.0
    gain = oi.Gain(net, [("a", 1, 5000.0), ("b", 1, 5100.0)], length=5000.0, ratio=0.25)
    inc = gain.increments(np.array([math.log(2.0), math.log(2.0)]))
    k = net.first[1] + 25  # the cell holding 5000 m
    assert 0.8 * math.log(2.0) < inc[0][k] < math.log(2.0)  # shared out, not added
    oi.apply(tr, inc)
    assert tr.c[0] == 0.0 and (tr.c >= 0).all()
    tr2 = Transport(net, np.full(3, 1000.0 * 10_000), conc=1000.0)
    oi.apply(tr2, gain.increments(np.array([-5.0, -5.0])), space="linear")  # linear: kept at or above 0
    assert (tr2.c >= 0).all()


def _tidal(t, phase=0.0):
    return 1000.0 * (1.0 + 0.5 * np.sin(2 * np.pi * (t - phase) / (12.42 * 3600)))


def test_the_tides_timing_is_not_taken_for_salt_but_a_bias_is():
    net = line()
    dt, n = 300, 400
    t = np.arange(n) * dt
    window = 25 * 3600 // dt
    for obs, expect in ((_tidal(t, phase=3600.0), 0.0), (1.5 * _tidal(t), math.log(1.5))):
        observed = obs[:, None].copy()
        observed[np.arange(n) % 3 != 0] = np.nan  # readings every 15 minutes
        a = oi.Assimilation(net, [("g", 1, 5000.0)], observed, [n - 1], window, length=5000.0)
        tr = Transport(net, np.full(3, 1000.0 * 10_000))
        for r in range(n):
            tr.c[:] = _tidal(t[r])  # the model's tide, on time
            a(r, tr)
        d = a.log[0]["gauges"][0]["innovation"]
        assert d == pytest.approx(expect, abs=0.02), (d, expect)
        assert a.log[0]["gauges"][0]["readings"] == window // 3


def test_a_gauge_with_too_few_readings_or_a_fault_is_left_out():
    net = line()
    n, window = 400, 300
    observed = np.full((n, 3), np.nan)
    observed[::3, 0] = 4000.0  # a factor of 4 off the model: a fault
    observed[n - 30::3, 1] = 1000.0  # only the last 2.5 hours
    observed[::3, 2] = 1100.0
    a = oi.Assimilation(net, [("fault", 1, 1000.0), ("short", 1, 5000.0), ("fine", 1, 9000.0)], observed, [n - 1], window)
    tr = Transport(net, np.full(3, 1000.0 * 10_000), conc=1000.0)
    for r in range(n):
        a(r, tr)
    g = {x["name"]: x for x in a.log[0]["gauges"]}
    assert g["fault"]["left_out"] == "beyond the largest innovation"
    assert g["short"]["left_out"] == "too few readings"
    assert g["fine"]["innovation"] == pytest.approx(math.log(1.1), abs=1e-6) and a.log[0]["used"] == 1


# --- Through the driver -------------------------------------------------------------------

DT = 300


def _setup(records=3 * 288, sea=10_000.0):
    """Three channels of 10 km to the sea at node 3, a river of 100 at node 0, a tide."""
    net = line(lam=300.0, boundary_nodes=[3])
    t = np.arange(records + 1) * DT
    q = 50.0 + 400.0 * np.sin(2 * np.pi * t / (12.42 * 3600))
    flow = np.repeat(np.repeat(q[:, None, None], 3, axis=1), 2, axis=2)
    vol = np.full((records + 1, 3), 1000.0 * 10_000)
    water = State(0, float(DT), flow, vol, np.zeros((records + 1, 0)), np.zeros((records + 1, 0)), q[:, None].copy())
    g = qual_driver.Grid(net, [0, 1, 2, 3], [1, 2, 3], [], ["river"], np.array([0]), np.array([False]), [],
                         np.full(3, 10_000.0 / 0.3048), 0, DT)
    src = qual_driver.Sources({"river": np.full(records + 1, 100.0)}, {3: np.full(records + 1, sea)}, [])
    return water, src, g


def test_a_run_carried_on_from_a_snapshot_is_the_run_itself():
    water, src, g = _setup()
    sts = [("a", 1, 5000.0), ("b", 2, 2000.0)]
    snaps = {}
    rec, out, tr, _ = qual_driver.run(water, src, g, 0, 864, sts, 100.0, every=3,
                                      tally=lambda r, b, *_: snaps.update({r: oi.snapshot(b)}) if r == 432 else None)
    rec2, out2, tr2, check = qual_driver.run(water, src, g, 432, 864, sts, 100.0, every=3, start=snaps[432])
    assert np.allclose(out2[-1], out[-1]) and np.allclose(tr2.c, tr.c)
    assert abs(check["unaccounted"]) < 1e-6 * check["mass_end"]


def test_snapshot_keeps_flooded_water_and_salt_when_the_original_advances():
    net = Network(2, [0], [1], [100.], [0.], basins=[Basin(1, [], [], [0], [1])])
    tr = Transport(net, np.array([100.]), conc=10., basin_volume=[np.array([10.])])
    tr.cb[0][:] = 1.
    saved = oi.snapshot(tr)
    mass = saved.mass()
    water = Water(10., np.array([90.]), np.array([[0., 1.]]),
                  basin_volume=[np.array([20.])], basin_flow=[np.array([1.])])
    tr.step(water)
    assert saved.mass() == mass
    np.testing.assert_array_equal(saved.vb[0], [10.])
    np.testing.assert_array_equal(saved.cb[0], [1.])
    # Continue the saved branch and recover the uninterrupted basin and channel state.
    saved.step(water)
    np.testing.assert_allclose(saved.cb[0], tr.cb[0])
    np.testing.assert_allclose(saved.c, tr.c)
    saved.cb[0][0] = 99.
    saved.vb[0][0] = 99.
    assert tr.cb[0][0] != 99. and tr.vb[0][0] != 99.


def test_a_forecast_started_from_the_gauges_is_nearer_the_truth_at_a_gauge_held_out():
    # The truth's sea is saltier than the model's: the model runs fresh.
    water, src_true, g = _setup(sea=14_000.0)
    _, src_model, _ = _setup(sea=10_000.0)
    given, held = [("given", 2, 5000.0)], [("held", 2, 2000.0)]  # 5 and 8 km from the sea
    rec, truth, _, _ = qual_driver.run(water, src_true, g, 0, 864, given + held, 100.0, every=3)
    observed = np.full((865, 1), np.nan)
    observed[rec, 0] = truth[:, 0]
    at = 576  # the forecast's start, two days in
    snaps = {}
    _, free, _, _ = qual_driver.run(water, src_model, g, 0, 864, given + held, 100.0, every=3,
                                    tally=lambda r, b, *_: snaps.update({r: oi.snapshot(b)}) if r == at - 303 else None)
    a = oi.Assimilation(g.net, given, observed, [at], 300, length=10_000.0, base=100.0)  # the river's own
    rec_b, fc, _, check = qual_driver.run(water, src_model, g, at - 303, 864, given + held, 100.0, every=3,
                                          start=snaps[at - 303], assimilate=a)
    assert a.log and a.log[0]["gauges"][0]["innovation"] > 0.05  # the model was too fresh
    assert check["assimilated"] > 0 and abs(check["unaccounted"]) < 1e-6 * check["mass_end"]
    first_day = (rec_b > at) & (rec_b <= at + 288)
    k = np.searchsorted(rec, rec_b[first_day])
    err_free = np.abs(free[k, 1] - truth[k, 1]).mean()
    err_assim = np.abs(fc[first_day, 1] - truth[k, 1]).mean()
    assert err_assim < 0.8 * err_free, (err_assim, err_free)


def test_a_carried_on_run_needs_the_prescribed_land():
    water, src, g = _setup(records=30)
    tr = Transport(g.net, np.full(3, 1e7))
    with pytest.raises(ValueError, match="prescribed"):
        qual_driver.run(water, src, g, 0, 30, [], 100.0, land="salt-balance", start=tr)


# --- The region's side --------------------------------------------------------------------

def test_the_regions_gauges_and_those_held_out_are_apart_and_its_forecast_unchanged():
    cfg = tomllib.loads((ROOT / "regions/sf-bay-delta/dsm2.toml").read_text(encoding="utf-8"))
    s = assimilation.settings(cfg)
    assert s["use"] is False  # the live forecast starts from the model's own state until the skill check says otherwise
    given = {assimilation._key(e) for e in s["stations"]}
    held = {assimilation._key(e) for e in s["held_out"]}
    assert given and not given & held
    assert {assimilation._key(e) for e in cfg["ec_checks"]} <= held  # the validation page's stations are never given
    places = [(e["channel"], e["distance"]) for e in s["stations"] + cfg["assimilation"]["held_out"]]
    assert len(places) == len(set(places))
    for e in s["stations"] + cfg["assimilation"]["held_out"]:
        assert e["parameter"] == "specific_conductance" and isinstance(e["channel"], int)


def test_a_gauge_both_given_and_held_out_is_refused():
    e = {"name": "x", "source": "cdec", "site": "XYZ", "parameter": "specific_conductance"}
    with pytest.raises(ValueError, match="both given"):
        assimilation.check_apart([("x", 1, 10.0)], [e], [("x", 2, 10.0)], [dict(e)])
    with pytest.raises(ValueError, match="place"):
        assimilation.check_apart([("x", 1, 10.0)], [e], [("y", 1, 10.5)], [{**e, "site": "ABC"}])


def test_lead_days_are_scored_on_the_same_readings():
    t = 1000 + np.arange(1, 2 * 96 + 1) * 900
    meas = np.full(len(t), 1000.0)
    meas[96:150] = np.nan  # the second day under half read
    model, free = np.full(len(t), 1100.0), np.full(len(t), 1300.0)
    rows = assimilation.daily_errors(t, model, free, meas, 1000, 2)
    assert [r["lead_day"] for r in rows] == [0]
    s = assimilation.summarise([{**r, "gauge": "g"} for r in rows], 2)
    assert s[0]["free_rel_error"] == pytest.approx(0.3) and s[0]["assimilated_rel_error"] == pytest.approx(0.1)
    assert s[0]["skill"] == pytest.approx(1 - 0.1 / 0.3, abs=1e-4)


def test_the_skill_check_scores_the_forecasts_from_the_gauges_against_the_free_run():
    records = 5 * 288
    water, src_true, g = _setup(records, sea=14_000.0)
    _, src_model, _ = _setup(records, sea=10_000.0)
    given, held = [("given", 2, 5000.0)], [("held", 2, 2000.0)]
    rec, truth, _, _ = qual_driver.run(water, src_true, g, 0, records, given + held, 100.0, every=3)
    obs = np.full((records + 1, 2), np.nan)
    obs[rec] = truth
    s = assimilation.settings({"assimilation": {"base": 100.0, "stations": [{}]}})
    res = assimilation.hindcast(water, src_model, g, 0, records, records * DT, 100.0, s, given, held, obs,
                                every_days=1.0, spin_up_days=2.0, lead_days=1,
                                ways=(("once", 10_000.0, 100.0), ("cycled", 10_000.0, 100.0)),
                                cycle_days=1.0, cycle_hours=12.0, progress=lambda m: None)
    assert len(res["forecasts"]) == 3 and res["held_out_nearest_given_km"] == {"held": 3.0}
    for way in res["ways"]:
        day0 = way["held_out"][0]
        assert day0["lead_day"] == 0 and day0["n"] == 3 and day0["skill"] > 0.2, way["mode"]
        assert way["given"][0]["assimilated_rel_error"] < way["given"][0]["free_rel_error"]
        for f in way["forecasts"]:
            assert f["analyses"] == (1 if way["mode"] == "once" else 2) and f["salt_added"] > 0
    assert "| lead day |" in assimilation.markdown({**res, "run": "test"})
    import json
    json.dumps(assimilation.plain(res), allow_nan=False)

