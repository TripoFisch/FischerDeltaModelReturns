"""The coastal reach's publish and checks (fdmr_runner.coast, #113, #114,
#149, #150)."""

from calendar import timegm
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_runner import coast

HOUR = 3600
DAY = 86_400
T0 = timegm((2026, 11, 24, 0, 0, 0))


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


def test_the_models_levels_are_kept_over_their_days_and_boxes_from_before_the_top_level_fetched_again(tmp_path, monkeypatch):
    cfg = {"ofs": "x", "cycles": [3], "nowcast_h": 24, "forecast_hours": 6, "output_every_h": 3,
           "model_levels": {"keep": True, "names": ["u", "w"], "days": 1}}
    latest = T0 + 3 * HOUR
    now = latest + HOUR
    fetched = []

    def fake_fetch(cfg_, g, t, source, path, quality, bounds, now_, keep=None):
        fetched.append(t)
        np.savez(path, u=np.zeros(1), u_top=np.zeros(1))
        if keep:
            keep[1].parent.mkdir(parents=True, exist_ok=True)
            np.savez(keep[1], u=np.zeros(1, np.int16))
        return 10

    monkeypatch.setattr(coast, "fetch_box", fake_fetch)
    boxes = tmp_path / "boxes"
    boxes.mkdir()
    old = latest - DAY  # a box from before the top level was kept
    np.savez(boxes / f"{coast.stamp(old)}.npz", u=np.zeros(1))
    held, got = coast.gather(cfg, tmp_path, None, now, latest, 2, None, keep={"u": 40, "w": 41})
    want = coast.output_times(cfg, (now - 2 * DAY) // HOUR * HOUR, latest + 6 * HOUR)
    assert sorted(held) == want and sorted(fetched) == want and got == 10 * len(want)
    assert old in fetched  # fetched again for its top level
    levels = sorted(p.stem for p in (tmp_path / "levels").glob("*Z.npz"))
    assert levels == [coast.stamp(t) for t in want if (now - DAY) // HOUR * HOUR <= t <= latest]  # the last day only
    fc = tmp_path / "forecast" / coast.stamp(latest) / "levels"
    assert sorted(p.stem for p in fc.glob("*Z.npz")) == [coast.stamp(t) for t in want if t > latest]
    fetched.clear()
    coast.gather(cfg, tmp_path, None, now, latest, 2, None, keep={"u": 40, "w": 41})
    assert fetched == []  # all held
    # Off: what was kept is removed.
    (tmp_path / "levels" / "grid.npz").write_bytes(b"")
    assert coast.prepare_levels({**cfg, "model_levels": {"keep": False}}, tmp_path, None, latest) is None
    assert not (tmp_path / "levels").exists()
