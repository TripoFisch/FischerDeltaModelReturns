"""The coastal reach's publish and checks (fdmr_runner.coast, #113, #114,
#149, #150)."""

from calendar import timegm
import json
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_runner import coast

HOUR = 3600
DAY = 86_400
T0 = timegm((2026, 11, 24, 0, 0, 0))


def test_grid_preflight_accepts_only_matching_cache_without_network(tmp_path, monkeypatch):
    cfg = {"ofs": "wcofs", "box": [37, 39, -124, -122]}
    (tmp_path / "grid.npz").write_bytes(b"grid-fixture")
    settings = tmp_path / "grid.settings.json"
    settings.write_text(json.dumps(cfg, sort_keys=True))
    held = object()
    monkeypatch.setattr(coast.grid.Grid, "load", lambda p: held)
    monkeypatch.setattr(coast, "load", lambda p: cfg)
    monkeypatch.setattr(coast.noaa_ofs, "latest_cycle", lambda *a: pytest.fail("matching cached grid must not fetch"))
    assert coast.cached_grid(cfg, tmp_path) is held
    assert coast.main([str(tmp_path), str(tmp_path), "--grid-only"]) == 0
    settings.write_text(json.dumps({**cfg, "ofs": "other"}, sort_keys=True))
    assert coast.cached_grid(cfg, tmp_path) is None
    settings.write_text(json.dumps({**cfg, "box": [0, 1, 2, 3]}, sort_keys=True))
    assert coast.cached_grid(cfg, tmp_path) is None


def test_grid_preflight_bootstraps_with_deadline_then_stops(tmp_path, monkeypatch):
    cfg = {"ofs": "wcofs", "box": [37, 39, -124, -122], "cycles": [3], "forecast_hours": 72,
           "budget": {"request_s": 30, "retries": 1}}
    monkeypatch.setattr(coast, "load", lambda p: cfg)
    monkeypatch.setattr(coast.time, "time", lambda: T0)
    seen = []
    def latest(*args):
        seen.append(args[-1])
        return T0
    def prepare(cfg_, work, cycle, lim):
        assert cfg_ == cfg and work == tmp_path and cycle == T0
        seen.append(lim)
        return object()
    monkeypatch.setattr(coast.noaa_ofs, "latest_cycle", latest)
    monkeypatch.setattr(coast, "prepare_grid", prepare)
    monkeypatch.setattr(coast.mesh, "build", lambda *a: pytest.fail("grid preflight must not construct or publish fields"))
    assert coast.main([str(tmp_path), str(tmp_path), "--grid-only", "--stop-by", str(T0 + 240)]) == 0
    assert seen == [{"deadline": T0 + 240, "timeout": 30, "retries": 1}] * 2
    monkeypatch.setattr(coast.noaa_ofs, "latest_cycle", lambda *a: None)
    assert coast.main([str(tmp_path), str(tmp_path), "--grid-only", "--stop-by", str(T0 + 240)]) == 1


def test_the_wind_is_kept_for_what_floats_and_only_the_checks_own_field_dropped():
    hours = {t: {"u": np.zeros(3), "wind_u": np.ones(3), "wind_v": np.ones(3), "temperature_top": np.zeros(3),
                 "u_top": np.zeros(3), "v_top": np.zeros(3)} for t in (0, 3600)}
    coast.for_checks_only(hours)
    assert all(set(h) == {"u", "wind_u", "wind_v"} for h in hours.values())


def test_a_steady_offset_shows_as_one():
    rng = np.random.default_rng(3)
    cells, n = 5, 100
    cell = np.repeat(np.arange(cells), n)
    # The radar: each cell's own mean, and a tide-like swing about it.
    mean = 0.1 * (rng.random(cells) - 0.5) + 1j * 0.1 * (rng.random(cells) - 0.5)
    swing = 0.1 * np.exp(1j * np.linspace(0, 12 * np.pi, n))
    wr = mean[cell] + np.tile(swing, cells)
    wm = wr + 0.2j  # the model: the same, and 0.2 m/s more to the north
    s = coast.current_skill(wr, wm, cell)
    assert s["correlation"] < 0.6  # the offset lowers the score as a whole
    assert s["demeaned"]["correlation"] == pytest.approx(1.0) and s["demeaned"]["veering_deg"] == pytest.approx(0.0, abs=0.1)
    assert s["demeaned"]["rms_difference"] == pytest.approx(0.0, abs=1e-3)
    assert s["mesh_mean"][1] - s["radar_mean"][1] == pytest.approx(0.2, abs=1e-3)
    assert s["mesh_mean"][0] == pytest.approx(s["radar_mean"][0], abs=1e-3)
    wm2 = wm.copy()
    wm2[:400] = np.nan  # pairs without a model value are left out
    assert coast.current_skill(wr, wm2, cell)["pairs"] == 100
    assert coast.current_skill(wr[:10], wm[:10], cell[:10]) == {"pairs": 10}


def test_the_radar_is_scored_for_the_water_carried_and_the_top_level():
    # Radar cells on a 0.02 degree grid, a mesh node on each of them.
    lat, lon = 37.5 + 0.02 * np.arange(4), -123.4 + 0.02 * np.arange(5)
    glon, glat = np.meshgrid(lon, lat)
    m = SimpleNamespace(lon=glon.ravel(), lat=glat.ravel())
    ts = T0 + HOUR * np.arange(48)
    w = 2 * np.pi / (12.42 * HOUR)
    u = 0.2 * np.cos(w * ts)[:, None, None] + np.zeros((48, 4, 5))
    v = 0.2 * np.sin(w * ts)[:, None, None] + np.zeros((48, 4, 5))
    u[:, 0, 0] = np.nan  # a cell with no data
    radar = SimpleNamespace(t=ts.astype(float), lat=lat, lon=lon, u=u, v=v)
    hours = {}
    for i, t in enumerate(ts):
        top_u, top_v = u[i].ravel(), v[i].ravel()
        hours[int(t)] = {"u": 0.5 * np.nan_to_num(top_u), "v": 0.5 * top_v + 0.15,  # the carried water: slower, with a northward offset
                         "u_top": np.nan_to_num(top_u), "v_top": top_v}
    cfg = {"currents_check": {"server": "s", "dataset": "d", "near_m": 500.0, "name": "test",
                              "regions": [{"name": "west", "box": [37.0, 38.0, -123.5, -123.37]}, {"name": "none", "box": [0, 1, 0, 1]}]}}
    out = coast.currents_check(cfg, m, hours, int(ts[-1]), radar=radar)
    assert out["name"] == "test" and out["cells"] == 19 and out["hours"] == 48 and out["pairs"] == 19 * 48
    assert out["top_level"]["correlation"] == pytest.approx(1.0) and out["top_level"]["rms_difference"] == pytest.approx(0.0, abs=1e-6)
    assert out["correlation"] < out["demeaned"]["correlation"] == pytest.approx(1.0)
    assert out["mesh_mean"][1] == pytest.approx(0.5 * out["radar_mean"][1] + 0.15, abs=2e-3)
    assert "surface_view" not in out  # no views published
    west, none = out["regions"]
    assert west["cells"] == 7 and west["pairs"] == 7 * 48 and "top_level" in west  # the first two columns, less the empty cell
    assert none == {"name": "none", "cells": 0, "pairs": 0}
    assert coast.currents_check({}, m, hours, int(ts[-1]), radar=radar) is None
    line = coast.currents_line("the whole box", out)
    assert "top level 1.0" in line and "demeaned 1.0" in line


CFG = {"ofs": "x", "cycles": [3], "nowcast_h": 24, "forecast_hours": 6, "output_every_h": 3}


def test_the_cycle_fetches_the_missing_first_and_uses_boxes_from_before_the_top_level_as_they_are(tmp_path, monkeypatch):
    # The 12:20 UTC Delta cycle of 1 Dec 2026 refetched every box from before the top level (#150) at once
    # and ran past its 50 minutes. Now the missing come first, newest first, and an older box is fetched
    # again only after them, and only within the budget; until then it is used as it is.
    latest = T0 + 3 * HOUR
    now = latest + HOUR
    fetched = []

    def fake_fetch(cfg_, g, t, source, path, quality, bounds, now_, lim=None):
        fetched.append(t)
        np.savez(path, u=np.zeros(1), u_top=np.zeros(1))
        return 10

    monkeypatch.setattr(coast, "fetch_box", fake_fetch)
    one_at_a_time = coast.fetch_all
    monkeypatch.setattr(coast, "fetch_all", lambda todo, fetch, deadline, what: one_at_a_time(todo, fetch, deadline, what, workers=1))
    boxes = tmp_path / "boxes"
    boxes.mkdir()
    old = latest - DAY  # a box from before the top level was kept
    np.savez(boxes / f"{coast.stamp(old)}.npz", u=np.zeros(1))
    (boxes / f"{coast.stamp(old - 3 * HOUR)}.npz").write_bytes(b"not a file")  # unreadable: fetched again
    want = coast.output_times(CFG, (now - 2 * DAY) // HOUR * HOUR, latest + 6 * HOUR)
    # Out of time before it starts: nothing fetched, the older box used as it is.
    held, got, left = coast.gather(CFG, tmp_path, None, now, latest, 2, None, deadline=0.0)
    assert fetched == [] and got == 0 and sorted(held) == [old] and left == len(want)
    assert not (boxes / f"{coast.stamp(old - 3 * HOUR)}.npz").exists()
    # With time: everything, the older box last.
    held, got, left = coast.gather(CFG, tmp_path, None, now, latest, 2, None)
    assert sorted(held) == want and got == 10 * len(want) and left == 0
    assert sorted(fetched) == want and fetched[-1] == old  # fetched again for its top level, after the missing
    assert fetched[:2] == [latest + 6 * HOUR, latest + 3 * HOUR]  # the forecast first
    fetched.clear()
    coast.gather(CFG, tmp_path, None, now, latest, 2, None)
    assert fetched == []  # all held


def test_no_fetch_starts_once_the_time_for_fetching_is_spent(monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(coast.time, "time", lambda: clock[0])
    started = []

    def fetch(t):
        started.append(t)
        clock[0] += 60.0  # each fetch takes a minute
        if t == 3:
            raise OSError("HTTP Error 504: Gateway Time-out")
        return 5

    got, failed, left = coast.fetch_all([(t,) for t in range(1, 8)], fetch, 1000.0 + 210.0, "test", workers=1)
    assert started == [1, 2, 3, 4]  # at 0, 60, 120 and 180 s; none at 240 s, past the 210 s
    assert got == 15 and failed == [3] and left == [5, 6, 7]
    assert coast.deadline_in(None) is None
    assert coast.deadline_in(12.0) == pytest.approx(clock[0] + 720.0)
    assert coast.deadline_in(12.0, stop_by=1300.0) == 1300.0
    assert coast.limits({"budget": {"request_s": 120.0, "retries": 2}}, 5.0) == {"retries": 2, "timeout": 120.0, "deadline": 5.0}


def test_a_request_never_waits_past_its_deadline(monkeypatch):
    import urllib.error

    from fdmr_adapters import noaa_ofs

    clock = [0.0]
    waits = []

    def slow_gateway(req, timeout):
        waits.append(timeout)
        clock[0] += timeout  # the server keeps it waiting to the end, then fails
        raise urllib.error.URLError("504")

    monkeypatch.setattr(noaa_ofs.time, "time", lambda: clock[0])
    monkeypatch.setattr(noaa_ofs.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    monkeypatch.setattr(noaa_ofs.urllib.request, "urlopen", slow_gateway)
    with pytest.raises(noaa_ofs.OutOfTime):
        noaa_ofs.dap_shapes("https://example.test/x.nc", retries=4, timeout=120.0, deadline=200.0)
    assert waits == [120.0, 75.0]  # the second waits only what is left after the first and its 5 s pause
    assert clock[0] <= 200.0
    # Without a deadline: `retries` bounds how often it is asked again.
    clock[0], waits[:] = 0.0, []
    with pytest.raises(RuntimeError, match="giving up"):
        noaa_ofs.fetch_dap("https://example.test/x.nc", {"zeta": [(0, 0)]}, retries=2, timeout=30.0)
    assert waits == [30.0, 30.0, 30.0] and clock[0] == pytest.approx(90.0 + 5 + 10)


def test_the_models_levels_are_fetched_in_their_own_run_newest_first_within_its_budget(tmp_path, monkeypatch):
    cfg = {**CFG, "model_levels": {"keep": True, "names": ["u", "w"], "days": 1, "budget_min": 6.0}}
    latest = T0 + 3 * HOUR
    now = latest + HOUR
    fetched = []

    def fake_levels(cfg_, g, t, source, path, keep, now_, lim=None):
        fetched.append(t)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, u=np.zeros(1, np.int16))
        return 7

    monkeypatch.setattr(coast, "fetch_levels", fake_levels)
    (tmp_path / "levels").mkdir()
    stale = latest - 3 * DAY
    np.savez(tmp_path / "levels" / f"{coast.stamp(stale)}.npz", u=np.zeros(1))  # older than `days`: removed
    want = coast.output_times(cfg, (now - DAY) // HOUR * HOUR, latest + 6 * HOUR)
    kept, left = coast.gather_levels(cfg, tmp_path, None, now, latest, {"u": 40, "w": 41}, deadline=0.0)
    assert fetched == [] and left == len(want) and kept == 0  # out of time: none started, the next run goes on
    kept, left = coast.gather_levels(cfg, tmp_path, None, now, latest, {"u": 40, "w": 41})
    newest = sorted(want, reverse=True)
    assert sorted(fetched, reverse=True) == newest and left == 0 and kept == len(want)
    # Newest first, fetch_all's 4 at a time: the i-th to finish was among the i + 4 newest (#198).
    assert all(newest.index(t) < i + 4 for i, t in enumerate(fetched))
    assert sorted(p.stem for p in (tmp_path / "levels").glob("*Z.npz")) == [coast.stamp(t) for t in want if t <= latest]
    fc = tmp_path / "forecast" / coast.stamp(latest) / "levels"
    assert sorted(p.stem for p in fc.glob("*Z.npz")) == [coast.stamp(t) for t in want if t > latest]
    fetched.clear()
    coast.gather_levels(cfg, tmp_path, None, now, latest, {"u": 40, "w": 41})
    assert fetched == []  # all held
    # Off: what was kept is removed.
    (tmp_path / "levels" / "grid.npz").write_bytes(b"")
    assert coast.prepare_levels({**cfg, "model_levels": {"keep": False}}, tmp_path, None, latest) is None
    assert not (tmp_path / "levels").exists()
