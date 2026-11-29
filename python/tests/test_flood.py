"""The water against its flood stages, and the land lower than it (fdmr_runner.flood, issue #48)."""

import json

import numpy as np
import pytest

from fdmr_runner import flood, flood_build
from fdmr_runner.flood import FT, CFS


def test_category_counts_the_stages_reached():
    st = {"action": 2.0, "minor": 3.0, "moderate": 4.0, "major": 5.0}
    got = flood.category(np.array([1.0, 2.0, 2.9, 3.0, 4.5, 6.0, np.nan]), st)
    assert got.tolist() == [0, 1, 1, 2, 3, 4, -1]
    # Without an action stage, below flood stage is simply below.
    assert flood.category(np.array([2.5, 3.1]), {"minor": 3.0}).tolist() == [0, 2]


def test_stage_from_flow_through_the_rating():
    rating = [[10.0, 1000.0], [12.0, 3000.0], [14.0, 7000.0]]  # ft, cfs
    q = np.array([500.0, 1000.0, 2000.0, 7000.0, 9000.0]) * CFS
    stage, beyond, below = flood.stage_from_flow(q, rating)
    assert np.isnan(stage[0]) and below.tolist() == [True, False, False, False, False]
    assert stage[1:4] == pytest.approx(np.array([10.0, 11.0, 14.0]) * FT)
    assert stage[4] == pytest.approx(14.0 * FT) and beyond.tolist() == [False, False, False, False, True]


def test_runs_and_intervals():
    c = np.array([0, 0, 1, 2, 2, 0])
    assert flood.runs(c) == [[0, 0], [2, 1], [3, 2], [5, 0]]
    assert flood.intervals(np.array([False, True, True, False, True])) == [[1, 3], [4, 5]]


def line_reach(n=30, km=1.0, lat=38.0):
    """A straight river east along a parallel, `n` elements of `km`."""
    dlon = km * 1000 / (111_195 * np.cos(np.radians(lat)))
    return {
        "elements": [{"start_m": i * km * 1000, "end_m": (i + 1) * km * 1000, "width_m": 100} for i in range(n)],
        "lines": [[[-121 + i * dlon, lat], [-121 + (i + 1) * dlon, lat]] for i in range(n)],
    }, dlon


def test_a_river_gauges_stretch_runs_both_ways_along_it():
    geo, dlon = line_reach()
    got = flood.river_stretch(geo, -121 + 10.5 * dlon, 38.0)
    assert [k for k, _ in got] == list(range(5, 16))  # 5 km either way of the gauge's element (10)
    assert dict(got)[10] == 0.0
    assert flood.river_stretch(geo, -121 + 10.5 * dlon, 38.05) is None  # 5.5 km off the river


def test_a_network_gauges_stretch_follows_the_channels():
    # 1 -a- 2 -b- 3, and a long channel c from 2 to 4; the gauge is on a.
    g = {
        "elements": [{"id": 1, "up": 1, "down": 2, "start_m": 0, "end_m": 2000},
                     {"id": 2, "up": 2, "down": 3, "start_m": 0, "end_m": 2000},
                     {"id": 3, "up": 2, "down": 4, "start_m": 0, "end_m": 9000}],
        "lines": [[[-121.0, 38.0], [-120.98, 38.0]], [[-120.98, 38.0], [-120.96, 38.0]], [[-120.98, 38.0], [-120.98, 38.08]]],
    }
    got = dict(flood.network_stretch(g, -120.99, 38.0, reach_m=2500))
    assert got[0] == 0.0 and 0 < got[1] < 2500 and 0 < got[2] < 2500  # both reached through junction 2
    got = dict(flood.network_stretch(g, -120.99, 38.0, frozenset({1}), reach_m=2500))
    assert 1 not in got  # a channel another reach covers is skipped


def write_river(cdir, reach, n, flows, t0, step):
    import fdmr_py

    (cdir / reach).mkdir(parents=True, exist_ok=True)
    fdmr_py.write_field_file(str(cdir / reach / "2026-12-01.fdf"), reach, 1, n, 1, len(flows), t0, step,
                             [("flow", "m3/s", False, np.repeat(np.asarray(flows, float)[:, None], n, axis=1).ravel().tolist())])


def test_build_sets_the_rivers_flow_against_the_stages_and_shows_land_only_when_over(tmp_path):
    pytest.importorskip("fdmr_py")
    geo, dlon = line_reach()
    cdir, region = tmp_path / "cycle", tmp_path / "region"
    (cdir / "geometry").mkdir(parents=True)
    region.mkdir()
    (cdir / "geometry" / "river.json").write_text(json.dumps({"reach": "river", "dims": 1, **geo}))
    t0, step = 1_796_083_200, 900  # 2026-12-01T00:00Z
    flows = np.array([1000.0, 2000.0, 3500.0, 6000.0, 2500.0]) * CFS
    write_river(cdir, "river", 30, flows, t0, step)
    index = {"cycle": "2026-12-01T00:30Z", "now": "2026-12-01T00:30Z",
             "time": {"start": "2026-12-01T00:00Z", "step_s": step, "days": ["2026-12-01"]},
             "reaches": [{"id": "river", "kind": "river-routing", "dims": 1}]}
    # Stages at 11, 12, 13 ft on NAVD88 (zero 0); rating 10 ft at 1000 cfs to 14 ft at 7000.
    (region / "flood_stages.toml").write_text(
        '[[gauges]]\nid = "G1"\nsource = "nwps"\nname = "Gauge"\nlon = %f\nlat = 38.0\nreaches = ["river"]\n'
        'stage_ft = { action = 11.0, minor = 12.0, moderate = 13.0 }\nnavd88_m = 0.0\n'
        'rating = [[10.0, 1000.0], [12.0, 3000.0], [14.0, 7000.0]]\n'
        'rating_check = { river = { ratio = 1.0 } }\n' % (-121 + 10.5 * dlon), encoding="utf-8")
    # Two cells beside the gauge's element: ground 3.5 m and 4.2 m NAVD88 (12 ft is 3.66 m, 13.5 ft 4.11 m).
    (region / "flood_land.json").write_text(json.dumps({
        "gauges": ["G1"], "reaches": ["river"], "elements": {"river": 30},
        "cells": [[0, 0, 10, 3.5, -120.9, 38.001, -120.89, 38.002], [0, 0, 10, 4.2, -120.9, 38.002, -120.89, 38.003]]}))
    out = flood.build(region, cdir, index)
    own = next(s for s in out["stretches"] if s["element"] == 10)
    # 1000 cfs 10 ft below; 2000 11 ft action; 3500 12.25 ft minor; 6000 13.5 ft moderate; 2500 11.5 ft action.
    assert own["category"] == [[0, 0], [1, 1], [2, 2], [3, 3], [4, 1]]
    assert own["now"]["category"] == 2 and own["peak"]["category"] == 3
    assert len(out["stretches"]) == 11
    land = out["land"]["cells"]
    # The 3.5 m cell is below the water while it is over flood stage (steps 2, 3);
    # the 4.2 m cell never is (the highest level is 4.11 m).
    assert land == [{"cell": 0, "t0": t0, "step_s": step, "steps": [[2, 4]]}]


def test_a_gauge_is_not_compared_where_its_rating_or_datum_fails_its_check():
    geo, dlon = line_reach()
    cfg = {"level_datums": {"delta": {"datum": "NAVD88"}},
           "gauges": [{"id": "W", "lon": -121 + 3.5 * dlon, "lat": 38.0, "reaches": ["river"], "rating": [[1, 1], [2, 2]],
                       "rating_check": {"river": {"ratio": 13.0}}},
                      {"id": "V", "lon": -121 + 3.5 * dlon, "lat": 38.0, "reaches": ["delta"], "navd88_m": 7.6,
                       "datum_check": {"delta": {"mean_m": 8.4}}}]}
    index = {"reaches": [{"id": "river", "kind": "river-routing"}, {"id": "delta", "network": True}]}
    st, gaps = flood.stretches(cfg, index, lambda r: geo)
    assert st == []
    assert [g["gauge"] for g in gaps] == ["W", "V"]


def test_thin_keeps_the_rating_near_and_above_the_stages():
    rating = [(s / 10, s * 100.0) for s in range(0, 300)]  # 0 to 29.9 ft every 0.1
    got = flood_build.thin(rating, 20.0)
    assert got[0][0] < 18.0 <= got[1][0] and got[-1][0] == 29.9
    assert all(b[0] - a[0] >= 0.5 - 1e-9 for a, b in zip(got[1:-2], got[2:-1]))


def test_boxes_merge_runs_of_one_label():
    lab = np.array([[1, 1, -1, 2], [1, 1, -1, 2], [-1, 1, 1, -1]])
    got = sorted(flood_build.boxes(lab))
    assert got == [(1, 0, 2, 0, 2), (1, 2, 3, 1, 3), (2, 0, 2, 3, 4)]


def test_a_station_gauge_sets_its_own_measured_level_against_its_stages():
    from fdmr_store import Store, Value

    store = Store()
    store.put_values("rws", "lobith", "water_level", "m", [Value(1000, 11.2), Value(1600, 12.3)])
    cfg = {"gauges": [{"id": "lobith", "source": "rws", "name": "Lobith", "lon": 6.1, "lat": 51.85, "reaches": [],
                       "stage_m": {"minor": 12.0}, "station": {"source": "rws", "site": "lobith", "parameter": "water_level"}}]}
    out = {"gauges": [flood.gauge_entry(g, []) for g in cfg["gauges"]]}
    flood.measured_now(cfg, store, out, 2000)
    assert out["gauges"][0]["measured"] == {"t": 1600, "level_m": 12.3, "category": 2}
    assert out["gauges"][0]["stages_m"] == {"minor": 12.0} and out["gauges"][0]["model"] == []


def test_a_gauge_stands_in_a_mesh_only_inside_its_water():
    g = {"lon": [0.0, 1.0, 0.0], "lat": [0.0, 0.0, 1.0], "triangles": [[0, 1, 2]]}
    assert flood_build.in_mesh(g, 0.2, 0.2) and not flood_build.in_mesh(g, 0.8, 0.8)
