"""The surveys' own water against the model's (tools/validation/survey_wq,
#184), on a made-up cycle and made-up readings."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[2] / "tools" / "validation" / "survey_wq"
sys.path.insert(0, str(TOOL))

import observations  # noqa: E402

DAY = "2026-11-20"


def test_readings_take_surface_column_and_bottom_and_drop_the_implausible():
    ltmr = [{"survey": "FMWT", "sample_id": "a", "station": "405", "lon": "-122.02", "lat": "38.07", "area": "suisun_bay",
             "reach": "bay", "time_utc": "2026-11-20T17:00Z", "temperature_c": "14.0", "salinity_psu": "6.0",
             "temperature_bottom_c": "", "salinity_bottom_psu": "7.5"},
            {"survey": "Salvage", "sample_id": "s", "station": "CVP", "lon": "-121.5", "lat": "37.8", "area": "x", "reach": "delta",
             "time_utc": "2026-11-20T17:00Z", "temperature_c": "14", "salinity_psu": ""},
            {"survey": "STN", "sample_id": "b", "station": "1", "lon": "-121.7", "lat": "38.05", "area": "west_delta", "reach": "delta",
             "time_utc": "2026-11-20T18:00Z", "temperature_c": "99", "salinity_psu": "-1"}]
    bay = [{"net": "OT", "sample_id": "OT:1", "station": "433", "lon": "-122.0", "lat": "38.08", "area": "suisun_bay", "reach": "bay",
            "time_utc": "2026-11-20T18:30Z", "temperature_c": "", "salinity_psu": "", "temperature_avg_c": "",
            "salinity_avg_psu": "", "temperature_bottom_c": "13.0", "salinity_bottom_psu": "9.0"}]
    obs = observations.readings(ltmr, bay)
    got = sorted((o["survey"], o["position"], o["temperature_c"], o["salinity_psu"]) for o in obs)
    assert got == [("Baystudy_OT", "bottom", 13.0, 9.0), ("FMWT", "bottom", None, 7.5), ("FMWT", "surface", 14.0, 6.0)]
    st = observations.stations(obs)
    assert [(s["survey"], s["readings"]) for s in st] == [("Baystudy_OT", 1), ("FMWT", 2)]
    assert observations.readings(ltmr, bay, since="2027-01-01") == []


def _cycle(root: Path, name: str, now: str, temp_by_step, layered: bool = False) -> None:
    import fdmr_py

    c = root / name
    (c / "bay").mkdir(parents=True)
    (c / "geometry").mkdir()
    (c / "geometry" / "bay.json").write_text(json.dumps({"lon": [-122.30, -122.02, -121.95], "lat": [37.90, 38.07, 38.06]}))
    t0 = int(datetime.strptime(DAY, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    n, steps = 3, 24
    temp = [temp_by_step(k) + i for k in range(steps) for i in range(n)]
    sal = [10.0 + i for _ in range(steps) for i in range(n)]
    fdmr_py.write_field_file(str(c / "bay" / f"{DAY}.quality.fdf"), "bay:quality", 2, n, 1, steps, t0, 3600,
                             [("temperature", "degC", False, temp), ("salinity", "psu", False, sal)])
    entry = {"id": "bay", "time": {"days": [DAY]}}
    if layered:
        entry["layered"] = {"names": ["surface", "middle", "bed"]}
        lt = [temp_by_step(k) + i + 0.5 * layer for k in range(steps) for layer in range(3) for i in range(n)]
        ls = [10.0 + i + layer for k in range(steps) for layer in range(3) for i in range(n)]
        fdmr_py.write_field_file(str(c / "bay" / f"{DAY}.layers.fdf"), "bay:layers", 3, n, 3, steps, t0, 3600,
                                 [("temperature", "degC", False, lt), ("salinity", "psu", False, ls)])
    (c / "index.json").write_text(json.dumps({"cycle": name, "now": now, "reaches": [entry]}))


def test_each_reading_meets_the_cycle_that_holds_its_hour_in_its_past(tmp_path):
    pytest.importorskip("fdmr_py")
    import compare

    pub = tmp_path / "publish"
    _cycle(pub, "early", "2026-11-20T12:00Z", lambda k: 100.0)       # made before the reading: a forecast of it
    _cycle(pub, "after", "2026-11-21T00:00Z", lambda k: float(k), layered=True)  # its analysis
    _cycle(pub / "whatif", "w", "2026-11-20T20:00Z", lambda k: 500.0)  # what-ifs are not history
    obs = [{"survey": "FMWT", "sample_id": "a", "station": "405", "lon": "-122.021", "lat": "38.0705", "area": "suisun_bay", "reach": "bay",
            "time_utc": f"{DAY}T17:10Z", "position": "surface", "temperature_c": "18.0", "salinity_psu": "10.5"},
           {"survey": "Baystudy_OT", "sample_id": "b", "station": "433", "lon": "-122.02", "lat": "38.07", "area": "suisun_bay", "reach": "bay",
            "time_utc": f"{DAY}T05:00Z", "position": "bottom", "temperature_c": "4.0", "salinity_psu": "13.0"},
           {"survey": "FMWT", "sample_id": "c", "station": "x", "lon": "-121.0", "lat": "38.5", "area": "north_delta", "reach": "bay",
            "time_utc": f"{DAY}T05:00Z", "position": "surface", "temperature_c": "4.0", "salinity_psu": "1.0"}]
    cyc = compare.cycles([pub])
    assert [c["cycle"] for c in cyc] == ["early", "after"]
    ps, why = compare.pairs(obs, cyc, 1500.0)
    by = {(p["sample_id"], p["quantity"]): p for p in ps}
    a = by[("a", "temperature")]
    assert a["cycle"] == "after" and a["model_layer"] == "surface" and a["modelled"] == 18.0  # 17:00 step, node 1, surface layer
    assert a["lead_h"] == -6.8 and a["kind"] == "live"
    b = by[("b", "salinity")]  # 05:00: in the early cycle's past, which has no layers
    assert b["cycle"] == "early" and b["model_layer"] == "depth mean" and b["modelled"] == 11.0
    assert by[("b", "temperature")]["modelled"] == 101.0
    late = dict(obs[1], sample_id="d", time_utc=f"{DAY}T20:00Z")  # in the after cycle's past: its bed third
    d = {p["quantity"]: p for p in compare.pairs([late], cyc, 1500.0)[0]}
    assert d["salinity"]["model_layer"] == "bottom" and d["salinity"]["modelled"] == 13.0 and d["temperature"]["modelled"] == 22.0
    assert ("c", "temperature") not in by and why == {"farther than --near-m from the reach": 1}
    res = compare.summary(ps, obs, cyc, why, 1500.0)
    t = next(r for r in res["by_reach"] if r["quantity"] == "temperature" and r["position"] == "surface")
    assert t["n"] == 1 and t["bias"] == 0.0


def test_historical_windows_and_their_index_are_scored_as_cycles(tmp_path):
    pytest.importorskip("fdmr_py")
    import compare
    import historical

    assert historical.windows("2015-01-01", "2016-06-01", 12) == [("2015-01-01", "2016-01-01"), ("2016-01-01", "2016-06-01")]
    _cycle(tmp_path / "hist", "w", "2026-11-20T00:00Z", lambda k: float(k))
    ix = historical.index_for("20261121T0000Z", int(datetime(2026, 11, 21, tzinfo=timezone.utc).timestamp()), "bay", [DAY], ("2026-11-20", "2026-11-21"), 120, "input-x")
    (tmp_path / "hist" / "w" / "index.json").write_text(json.dumps(ix))
    (tmp_path / "hist" / "w" / "bay" / "x.fdf").write_text("")
    historical.keep_quality_only(tmp_path / "hist" / "w" / "bay")
    assert [p.name for p in (tmp_path / "hist" / "w" / "bay").iterdir()] == [f"{DAY}.quality.fdf"]
    cyc = compare.cycles([tmp_path / "hist"])
    assert cyc[0]["kind"] == "historical"
    obs = [{"survey": "EDSM", "sample_id": "a", "station": "x", "lon": "-122.021", "lat": "38.0705", "area": "suisun_bay", "reach": "bay",
            "time_utc": f"{DAY}T17:10Z", "position": "surface", "temperature_c": "", "salinity_psu": "11.0"}]
    ps, _ = compare.pairs(obs, cyc, 1500.0)
    assert [(p["kind"], p["quantity"], p["modelled"]) for p in ps] == [("historical", "salinity", 11.0)]
    res = compare.summary(ps, obs, cyc, {}, 1500.0)
    assert res["cycles_period"] == [DAY, DAY] and res["kinds"] == ["historical"] and "r2" in res["by_reach"][0]


def test_a_historical_window_is_published_whole_with_its_quality_days_only(tmp_path, monkeypatch):
    """historical.run_window's plumbing, DSM2 itself stood in for (it runs on the runner)."""
    pytest.importorskip("fdmr_py")
    import historical
    from fdmr_plugins.dsm2 import fields, grid, output, study
    from fdmr_runner import experiment

    def build(s, run_dir, start, end, live):
        run_dir.mkdir(parents=True)
        (run_dir / "config.inp").write_text("ENVVAR\nTEMPDIR x\nEND\n")
        seen["span"] = (start, end)
        seen["builds"] = seen.get("builds", 0) + 1
        return {"forebay_guard": {"reservoir": "clifton_court", "open_below_ft": -4.72}}

    def write_days(tidefile, reach, out_dir, start, end, qual_file=None):
        out_dir.mkdir(parents=True)
        for name in ("2016-01-01.fdf", "2016-01-01.quality.fdf", "2016-01-01.nodes.fdf"):
            (out_dir / name).write_text("x")
        return ["2016-01-01"]

    seen: dict = {}
    run = tmp_path / "work" / "run-x"
    (run / "out").mkdir(parents=True)
    for f in ("tide.h5", "ec.h5"):
        (run / "out" / f).write_text("")
    monkeypatch.setattr(experiment, "settings_for", lambda cfg: None)
    monkeypatch.setattr(study, "build", build)
    monkeypatch.setattr(study, "run_hydro", lambda s, d: 1.0)
    monkeypatch.setattr(study, "run_qual", lambda s, d, m: 1.0)
    monkeypatch.setattr(output, "files", lambda d: {"tidefile": run / "out" / "tide.h5", "ec": run / "out" / "ec.h5"})
    monkeypatch.setattr(grid, "read_channels", lambda t: [])
    monkeypatch.setattr(grid, "load", lambda p, c: ([], {}))
    monkeypatch.setattr(grid, "geometry", lambda reach, c, n: {"network": True, "lines": []})
    monkeypatch.setattr(fields, "write_days", write_days)
    monkeypatch.setattr("fdmr_runner.delta.temp_dir", lambda: tmp_path)
    monkeypatch.setattr(study, "forebay_report", lambda t, g: {"lowest_ft": -3.1, "hours_below_open": 0.0})
    cfg = {"grid": "g", "reach": "delta", "inputs": "input-x", "forebay_guard": {"open_wet": 0.5}}
    pub = historical.run_window(cfg, ("2016-01-01", "2016-01-02"), 120, tmp_path / "work", tmp_path / "out", None, False)
    a = experiment.midnight("2016-01-01")
    assert seen["span"] == (a - 120 * 86_400, a + 2 * 86_400)  # from the spin-up to a day past the window
    ix = json.loads((pub / "index.json").read_text())
    assert ix["run_kind"] == "historical" and ix["reaches"][0]["time"]["days"] == ["2016-01-01"]
    assert sorted(p.name for p in (pub / "delta").iterdir()) == ["2016-01-01.quality.fdf"]
    assert not any(p.name.startswith(".") for p in (tmp_path / "out").iterdir())  # no part-written folder left
    assert ix["forebay_guard"] == {"reservoir": "clifton_court", "open_below_ft": -4.72, "lowest_ft": -3.1,
                                   "hours_below_open": 0.0, "settings": {"open_wet": 0.5}}
    assert historical.run_window(cfg, ("2016-01-01", "2016-01-02"), 120, tmp_path / "work", tmp_path / "out", None, False) == pub
    assert seen["builds"] == 1  # published with the same guard: not run again
    (run / "out").mkdir(exist_ok=True)
    for f in ("tide.h5", "ec.h5"):
        (run / "out" / f).write_text("")
    historical.run_window({**cfg, "forebay_guard": {"open_wet": 0.4}}, ("2016-01-01", "2016-01-02"), 120,
                          tmp_path / "work", tmp_path / "out", None, False)
    assert seen["builds"] == 2  # made with other guard settings (or none, before #184): run again
