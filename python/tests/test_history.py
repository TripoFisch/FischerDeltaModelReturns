"""Historical experiments (#169, #170): forcing from tables, barriers, tracer
releases and where they went, segmented runs of our solver, the G-model,
and the experiments' own definitions and data."""

from __future__ import annotations

import csv
import json
import importlib.util
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins.dsm2 import history, study
from fdmr_plugins.dsm2.dss import PST
from fdmr_runner import experiment as ex

ROOT = Path(__file__).resolve().parents[2]
REGION = ROOT / "regions" / "sf-bay-delta"
DAY = 86_400


def t(text: str) -> int:
    return history.pst(text)


def test_a_daily_table_holds_through_its_day_and_an_hourly_one_is_drawn_between_hours(tmp_path):
    p = tmp_path / "d.csv"
    p.write_text("# a note\ntime,q\n1977-09-01,100\n1977-09-02,\n1977-09-03,300\n", encoding="utf-8")
    tt, cols = history.read_table(p)
    assert tt[0] == t("1977-09-01") and np.isnan(cols["q"][1])
    # 15-minute values from midnight: a value stamped at t covers the step ending at t.
    v = history.on_steps(tt, cols["q"], t("1977-09-01"), 900, 4 * 96 + 1, daily=True)
    assert v[1] == 100.0 and v[96] == 100.0  # the step ending at midnight is still the first day's
    assert v[97] == pytest.approx(200.0)  # a missing day bridged linearly
    assert v[2 * 96 + 1] == 300.0 and v[-1] == 300.0  # held past the end
    h = history.on_steps(np.array([t("1977-09-01T00:00"), t("1977-09-01T01:00")]), np.array([1.0, 3.0]),
                         t("1977-09-01"), 900, 5, daily=False)
    assert h == [1.0, 1.5, 2.0, 2.5, 3.0]


def test_forcing_is_written_under_every_matching_path_and_must_match_something():
    paths = ["/FILL+CHAN/RSAC155/FLOW//15MIN/FDMR-LIVE/", "/FILL+CHAN/RSAC155/FLOW//1DAY/FDMR-LIVE/",
             "/FILL+CHAN/RSAC054/STAGE//15MIN/FDMR-LIVE/", "/HIST+GATE/GL_CN/INSTALL//IR-DECADE/DWR-BDO/"]
    t0 = t("1977-09-01")
    tables = {"daily": (np.array([t0, t0 + DAY, t0 + 2 * DAY]), {"SAC": np.array([1.0, 2.0, 3.0])})}
    live = history.forcing_series(paths, tables, [history.Forced("rsac155", "flow", "daily", "SAC", "CFS")],
                                  [history.Held("GL_CN", "INSTALL", 0.0)], t0, t0 + 2 * DAY)
    got = {s.path: s for s in live}
    assert set(got) == {"/FILL+CHAN/RSAC155/FLOW//15MIN/", "/FILL+CHAN/RSAC155/FLOW//1DAY/", "/HIST+GATE/GL_CN/INSTALL//IR-DECADE/"}
    assert len(got["/FILL+CHAN/RSAC155/FLOW//15MIN/"].values) == 2 * 96 + 1
    assert list(got["/FILL+CHAN/RSAC155/FLOW//1DAY/"].values) == [1.0, 1.0, 2.0]
    assert got["/HIST+GATE/GL_CN/INSTALL//IR-DECADE/"].points == [(t0, 0.0)]
    with pytest.raises(ValueError, match="no such series"):
        history.forcing_series(paths, tables, [history.Forced("ROLD034", "FLOW-EXPORT", "daily", "SAC", "CFS")], [], t0, t0 + DAY)
    assert history.forcing_series(paths, tables, [history.Forced("ROLD034", "FLOW-EXPORT", "daily", "SAC", "CFS", optional=True)],
                                  [], t0, t0 + DAY) == []


def test_a_barrier_is_a_gate_installed_by_the_clock(tmp_path):
    b = history.Barrier("dutch_slough_barrier", 274, 223, t("1977-09-22"), t("1978-02-08"))
    grid, rules = history.barrier_tables([b])
    assert "dutch_slough_barrier  channel  274  223" in grid
    assert "dutch_slough_barrier  barrier  1.000  300.000  20.000  9999.000  0.6500  0.6500  gate_open" in grid
    assert '"SET gate_install(gate=dutch_slough_barrier) TO 1.0"  "DATETIME >= 22SEP1977 00:00 AND DATETIME < 08FEB1978 00:00"' in rules
    assert '"DATETIME < 22SEP1977 00:00 OR DATETIME >= 08FEB1978 00:00"' in rules
    (tmp_path / "hydro.inp").write_text("GRID\nchannels.inp\nEND\nOPERATION\nrules.inp\nEND\n", encoding="utf-8")
    added = history.add_barriers(tmp_path, ["hydro.inp", "qual_ec.inp"], [b])
    text = (tmp_path / "hydro.inp").read_text(encoding="utf-8")
    assert "history_barrier_grid.inp" in text and "history_barrier_oprule.inp" in text
    assert added[0]["input"] == "barrier dutch_slough_barrier"
    with pytest.raises(ValueError, match="removed before"):
        history.barrier_tables([history.Barrier("x", 1, 2, t("1978-01-01"), t("1977-01-01"))])


def test_a_one_way_barrier_passes_water_through_flapgated_pipes_one_way(tmp_path):
    b = history.Barrier("one_way", 274, 223, t("1977-09-22"), t("1978-01-13"), pipes=9, pipe_op="unidir_to_node")
    grid, _ = history.barrier_tables([b, history.Barrier("shut", 54, 48, t("1977-10-28"), t("1977-12-02"))])
    assert "one_way  barrier  1.000  300.000  20.000  9999.000  0.6500  0.6500  gate_open" in grid  # the rock
    assert "GATE_PIPE_DEVICE" in grid and "one_way  pipes  9  2.000  -3.641  0.6000  0.6000  unidir_to_node" in grid
    assert "shut  pipes" not in grid  # a barrier without pipes has none
    assert "GATE_PIPE_DEVICE" not in history.barrier_tables([history.Barrier("x", 1, 2, 0, DAY)])[0]
    (tmp_path / "hydro.inp").write_text("GRID\nchannels.inp\nEND\nOPERATION\nrules.inp\nEND\n", encoding="utf-8")
    how = history.add_barriers(tmp_path, ["hydro.inp"], [b])[0]["how"]
    assert "9 pipes" in how and "only from channel 274 into node 223" in how
    with pytest.raises(ValueError, match="pipe_op"):
        history.Barrier("x", 1, 2, 0, DAY, pipes=1, pipe_op="westward")


def test_1977s_barriers_are_each_scenarios_and_only_dutch_slough_differs():
    exp = next(e for e in ex.load(REGION, "experiments_history.toml") if e["name"] == "dutch-slough-barrier-1977")
    made = {b["name"]: ex.barrier_of(b) for b in exp["barrier"]}
    dutch = {n for n in made if n.startswith("dutch_slough")}
    sc = {s["name"]: set(s.get("barriers", [])) for s in exp["scenario"]}
    others = set(made) - dutch
    assert others == {"old_river_1977", "old_river_fish_closure_1977"}
    for name, used in sc.items():
        assert used - dutch == others and len(used & dutch) == (0 if name == "no-dutch-barrier" else 1), name
    for n in dutch:  # the same place and dates, built three ways
        assert (made[n].channel, made[n].node, made[n].closed, made[n].opened) == (274, 223, t("1977-09-22"), t("1978-01-13"))
    assert made["dutch_slough_barrier"].pipes == 0
    assert made["dutch_slough_one_way_9"].pipes == 9 and made["dutch_slough_one_way_36"].pipes == 36
    assert {made[n].pipe_op for n in dutch if made[n].pipes} == {"unidir_to_node"}  # out westward only
    fish = made["old_river_fish_closure_1977"]
    assert fish.closed == t("1977-10-28") and fish.opened == t("1977-12-02") and fish.pipes == 0
    assert exp["effect_to"] == "1978-01-13"


def test_the_check_finds_a_barrier_on_a_gate_the_study_already_has(tmp_path):
    from fdmr_plugins.dsm2 import qual_driver

    tf = tmp_path / "hydro.h5"
    _line_tidefile(tf)
    g = qual_driver.grid(tf)
    exp = {"barrier": [{"name": "ours", "channel": 1, "node": 2}, {"name": "clash", "channel": 2, "node": 3},
                       {"name": "far", "channel": 2, "node": 1}, {"name": "gone", "channel": 9, "node": 1}]}
    gates = [{"name": "dwr_gate", "node": 3, "channel": 2}, {"name": "ours", "node": 2, "channel": 1}]
    assert ex.barrier_problems(exp, g, gates) == [
        "barrier clash: the study's gate dwr_gate already stands at channel 2's end at node 3",
        "barrier far: channel 2 has no end at node 1",
        "barrier gone: no channel 9",
    ]


def test_a_release_marks_its_inflow_for_its_hours():
    r = history.Release("r20000417", t("2000-04-17"), 24)
    v = history.release_values(r, t("2000-04-16"), 4 * 96)
    assert sum(1 for x in v if x) == 96 and v[96] == 0.0 and v[97] == history.CONC and v[192] == history.CONC and v[193] == 0.0


def test_fluxes_count_toward_the_sections_node_and_out_by_external_flows():
    # Two channels: 0 from node 10 to 20, 1 from node 20 to 30. Sections: through channel 0 toward node 20,
    # through channel 1 toward node 20 (against its direction), and out by flow "cvp".
    secs = [history.Section("a", 0, 20), history.Section("b", 1, 20), history.Section("x", flows=("cvp", "nothing")),
            history.Section("c", 5, 1)]
    fx = history.Fluxes(secs, [0, 1], np.array([0, 1]), np.array([1, 2]), [10, 20, 30], ["cvp"], 1, 300.0)
    assert fx.ends == [(0, 0, 1), (1, 1, 0)] and fx.qx == [(2, 0)]
    assert fx.missing == ["x: external flow nothing", "c: channel 5"]
    flow = np.array([[2.0, 2.0], [-1.0, -1.0]])  # channel 1 runs toward its up node, node 20
    fx.add(t("2000-04-17T00:05"), flow, {(0, 1): np.array([10.0]), (1, 0): np.array([4.0])},
           np.array([-0.5]), {0: np.array([6.0])})
    assert fx.mass[:, 0].tolist() == [2.0 * 10 * 300, 1.0 * 4 * 300, 0.5 * 6 * 300, 0.0]
    fx.add(t("2000-04-17T00:10"), flow, {(0, 1): np.array([0.0]), (1, 0): np.array([0.0])}, np.array([0.7]), {0: np.array([6.0])})
    assert fx.mass[2, 0] == 0.5 * 6 * 300  # an inflow by an external flow takes nothing out
    assert history.shares(fx.mass[:, 0], np.array(12_000.0))[0] == pytest.approx(50.0)


def test_a_long_run_is_cut_into_segments_each_started_early():
    s, e = t("1977-04-01"), t("1977-04-01") + 150 * DAY
    cuts = history.segments(s, e, 60, 3)
    assert cuts == [(s, s, s + 60 * DAY), (s + 57 * DAY, s + 60 * DAY, s + 120 * DAY),
                    (s + 117 * DAY, s + 120 * DAY, e)]
    assert history.segments(s, s + 10 * DAY, 60, 3) == [(s, s, s + 10 * DAY)]

    @dataclass
    class Rec:
        a: np.ndarray
        b: np.ndarray

    r = history.tail(Rec(np.arange(10), np.arange(20).reshape(10, 2)), 4)
    assert r.a.tolist() == [4, 5, 6, 7, 8, 9] and r.b.shape == (6, 2)


def test_levels_are_each_days_highest_and_lowest():
    t0 = t("1977-09-27")
    z = np.concatenate([np.sin(np.arange(288) / 288 * 4 * np.pi), [np.nan] * 10])
    ext = history.daily_extremes(t0, 300, z)
    assert list(ext) == ["1977-09-27"] and ext["1977-09-27"]["high"] == pytest.approx(1.0, abs=1e-3)


def gmodel():
    spec = importlib.util.spec_from_file_location("gmodel", ROOT / "tools" / "validation" / "history" / "gmodel.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_g_model_is_salty_in_a_drought_and_fresh_in_a_flood():
    g = gmodel()
    n = 96 * 30
    z = 3.0 * np.sin(np.arange(n + 84) * 2 * np.pi / (12.42 * 4))
    rms = np.full(n, 2.0)
    dry = g.g_model(np.full(n, 4000.0), z, rms, g0=4000.0)
    wet = g.g_model(np.full(n, 100_000.0), z, rms, g0=100_000.0)
    assert dry.mean() > 15_000 and wet.mean() < 3_000 and wet.min() >= g.FLOOR
    # Steady outflow keeps the antecedent outflow where it is.
    assert g.antecedent_outflow(np.full(100, 5000.0))[-1] == pytest.approx(5000.0)
    with pytest.raises(ValueError, match="21 hours"):
        g.g_model(np.full(n, 4000.0), z[:n], rms)


def test_samples_are_scored_at_their_own_times_in_their_own_quantity():
    exp = {"scenario": [{"name": "full-closure"}, {"name": "no-dutch-barrier", "without": True}],
           "chloride": {"slope": 0.5, "intercept": -100.0}}
    series = {"full-closure": {"D15/ec/at": {"1977-10-04T10:00": 1000.0}}, "no-dutch-barrier": {}}
    rows = [{"station": "D15", "time": "1977-10-04T10:00", "quantity": "ec", "value": 900.0},
            {"station": "D15", "time": "1977-10-04T10:00", "quantity": "chloride", "value": 350.0},
            {"station": "D15", "time": "1977-10-05T10:00", "quantity": "ec", "value": 1.0}]
    out = {(r["station"], r["quantity"]): r for r in ex.score_samples(exp, series, rows)}
    assert out[("D15", "ec")]["scenarios"]["full-closure"] == {"n": 1, "measured_mean": 900.0, "model_mean": 1000.0,
                                                          "mean_difference": 100.0, "mean_abs_difference": 100.0}
    assert out[("D15", "chloride")]["scenarios"]["full-closure"]["model_mean"] == 400.0
    assert "no-dutch-barrier" not in out[("D15", "ec")]["scenarios"]
    assert ex.at_times([0.0, 10.0, None], t("1977-10-04"), ["1977-10-04T00:07:30", "1977-10-04T06:00"], 900) == {"1977-10-04T00:07:30": 5.0}


def test_a_tracer_experiment_sets_each_share_beside_the_other_models():
    exp = {"name": "x", "title": "x", "what": "", "run_from": "2000-03-01", "judge_to": "2000-09-30",
           "scenario": [{"name": "historical", "label": "h"}], "release": [{"name": "r1", "start": "2000-04-17"}],
           "section": [{"name": "cvp"}, {"name": "martinez"}], "other_model": {"name": "FDM"}}
    tracers = {"historical": {"qual": {"r1": {"cvp": 10.0, "martinez": 40.0}}, "ours": {"r1": {"cvp": 12.0, "martinez": float("nan")}},
                              "missing": ["m"]}}
    out = ex.score_tracer(exp, tracers, {("historical", "r1", "cvp"): 8.7, ("historical", "r1", "martinez"): 48.7})
    cvp = next(r for r in out["shares"] if r["section"] == "cvp")
    assert cvp["qual_less_other"] == pytest.approx(1.3) and cvp["ours_less_other"] == pytest.approx(3.3)
    assert out["summary"]["qual"]["pairs"] == 2 and out["summary"]["ours"]["pairs"] == 1 and out["missing"] == ["m"]


def test_the_historical_experiments_are_complete_and_their_data_present():
    exps = {e["name"]: e for e in ex.load(REGION, "experiments_history.toml")}
    assert set(exps) == {"mossdale-tracer-2000", "mossdale-tracer-2001", "dutch-slough-barrier-1977"}
    for e in exps.values():
        folder = REGION / "experiments" / e["name"]
        assert e["run_from"] < e["judge_from"] < e["judge_to"]
        if e.get("release"):
            fdm = ex.read_other_shares(folder / e["other_model"]["file"])
            for sc in e["scenario"]:
                for r in e["release"]:
                    assert e["judge_from"] <= r["start"] < e["judge_to"]
                    for s in e["section"]:
                        assert (sc["name"], r["name"], s["name"]) in fdm, (e["name"], sc["name"], r["name"], s["name"])
                    assert r["name"] == r["name"].lower() and len(r["name"]) <= 16  # a QUAL constituent's name
            for s in e["section"]:
                assert ("channel" in s) == ("node" in s) and ("channel" in s) != bool(s.get("flows"))
            continue
        fc = e["forcing"]
        tables = {k: history.read_table(folder / fc[k]) for k in ("daily", "hourly")}
        for f in fc["series"]:
            history.Forced(**f)
            tt, cols = tables[f["table"]]
            assert f["column"] in cols and np.isfinite(cols[f["column"]]).sum() > 0.9 * len(tt)
            assert tt[0] <= t(e["run_from"]) - DAY and tt[-1] >= t(e["judge_to"]) + DAY
        for h in fc["held"]:
            history.Held(**h)
        assert fc["depletion"]["column"] in tables["daily"][1]
        if fc["depletion"].get("less"):  # the source's own figure for the reference year's same days (#170)
            ref = tables["daily"][1][fc["depletion"]["less"]]
            assert np.isfinite(ref).all() and fc["depletion"]["less"].endswith(str(fc["reference_year"]))
        names = {s["name"] for s in e["station"]}
        with open(folder / e["samples"], newline="", encoding="utf-8") as f:
            sampled = {r["station"] for r in csv.DictReader(x for x in f if not x.startswith("#"))}
        assert sampled <= names, sampled - names
        assert {s["station"] for s in e["summary"]} <= names
        for b in e["barrier"]:
            assert e["run_from"] < b["closed"] < b["opened"] <= e["judge_to"]
        assert sum(1 for s in e["scenario"] if s.get("without")) == 1
        measured = ex.read_table(folder / "measured.csv", "quantity")
        for st in e["station"]:
            if st["quantity"].startswith("stage"):
                days = [d for d in measured.get((st["name"], st["quantity"]), {}) if e["judge_from"] <= d < e["judge_to"]]
                assert len(days) >= 100, (st["name"], st["quantity"], len(days))


def test_the_tide_at_the_boundary_stays_in_the_tides_range():
    _, cols = history.read_table(REGION / "experiments" / "dutch-slough-barrier-1977" / "hourly.csv")
    z = cols["mtz_stage_ft"] * 0.3048
    assert np.isfinite(z).all() and -1.5 < z.min() and z.max() < 3.5
    assert 2000 < np.median(cols["mtz_ec"]) < 40_000


def test_the_lowest_forced_tide_is_found_inside_the_window_and_only_in_stage_series():
    hours = np.array([t("1977-06-01T00:00") + 3600 * k for k in range(6)])
    tables = {"hourly": (hours, {"z": np.array([1.0, -0.4, 0.2, np.nan, -0.9, 0.5]),
                                 "ec": np.array([-5.0] * 6)})}
    stage = history.Forced("RSAC054", "STAGE", "hourly", "z", "FEET")
    ec = history.Forced("RSAC054", "EC", "hourly", "ec", "UMHOS/CM")
    assert history.lowest_stage(tables, [stage, ec], hours[0], hours[-1]) == hours[4]
    assert history.lowest_stage(tables, [stage], hours[0], hours[3]) == hours[1]  # the window's own lowest
    assert history.lowest_stage(tables, [ec], hours[0], hours[-1]) is None


def test_the_check_runs_hydro_again_round_the_forced_tides_lowest_water(tmp_path, monkeypatch):
    (tmp_path / "exp").mkdir()
    (tmp_path / "exp" / "hourly.csv").write_text(
        "time,z\n1977-04-01T00:00,2.0\n1977-06-07T04:00,-0.5\n1977-09-01T00:00,1.0\n", encoding="utf-8")
    exp = {"dir": str(tmp_path / "exp"), "run_from": "1977-04-01", "judge_to": "1977-09-30",
           "forcing": {"hourly": "hourly.csv", "series": [{"b": "RSAC054", "c": "STAGE", "table": "hourly",
                                                           "column": "z", "units": "FEET"}]}}
    run = tmp_path / "run"
    run.mkdir()
    text = "ENVVAR\nNAME VALUE\nSTART_DATE 01APR1977\nSTART_TIME 0000\nEND_DATE 01OCT1977\nEND_TIME 0000\nEND\n"
    (run / "config.inp").write_text(text, encoding="utf-8")
    seen = []

    def hydro(s, run_dir):
        env = ex.inp.envvars((run_dir / "config.inp").read_text(encoding="utf-8"))
        seen.append((env["START_DATE"], env["END_DATE"]))
        raise RuntimeError("hydro failed with status 13")

    monkeypatch.setattr(ex.study, "run_hydro", hydro)
    said = ex.lowest_week(exp, None, run, text)
    # The lowest water (7 June) is linearly the lowest hour; HYDRO starts five days before and ends two after.
    assert seen == [("02JUN1977", "09JUN1977")]
    assert said.startswith("FAILED 02JUN1977 to 09JUN1977") and "status 13" in said
    assert (run / "config.inp").read_text(encoding="utf-8") == text  # the run's own window put back


def test_the_experiments_file_names_only_known_fields():
    doc = tomllib.loads((REGION / "experiments_history.toml").read_text(encoding="utf-8"))
    known = {"name", "title", "what", "refs", "inputs", "study", "run_from", "judge_from", "judge_to", "effect_from",
             "effect_to", "release_inflow", "other_model", "scenario", "release", "section", "samples", "chloride",
             "forcing", "barrier", "summary", "station"}
    for e in doc["experiment"]:
        assert set(e) <= known, set(e) - known


def test_settings_find_an_input_sets_study_below_its_top_folder(tmp_path):
    (tmp_path / "set" / "2023HistoricalUpdate" / "studies" / "historical").mkdir(parents=True)
    (tmp_path / "set" / "2023HistoricalUpdate" / "studies" / "historical" / "config.inp").write_text("", encoding="utf-8")
    assert ex.find_study(tmp_path / "set", "studies/historical") == tmp_path / "set" / "2023HistoricalUpdate" / "studies" / "historical"
    assert ex.find_study(tmp_path / "none", "studies/historical") == tmp_path / "none" / "studies" / "historical"
    s = ex.settings_for({"inputs": "a", "study": "b", "version": "V", "reference_year": 2024, "replace": ["X"],
                         "version_settings": ["Y"]}, {"forcing": {"reference_year": 2015}})
    assert s.replace == ["X"] and s.reference_year == 2015 and s.version_settings == ["Y"]
    assert isinstance(s, study.RunSettings)
    s = ex.settings_for({"inputs": "a", "study": "b", "version": "V", "reference_year": 2024, "replace": ["X"],
                         "version_settings": ["Y"]})
    assert s.replace == [] and s.reference_year == 2024


def test_pst_is_dsm2s_clock():
    assert t("1977-09-22") % DAY == PST


def _line_tidefile(path: Path, days: float = 3.0) -> int:
    """A tidefile of two channels in a line, nodes 1 -> 2 -> 3, steady: 100 cfs
    in at node 1 ("vernalis"), 40 out at node 2 ("cvp"), 60 on to the level
    boundary at node 3. Returns its first time (UTC)."""
    import h5py

    n = int(days * 288) + 1
    with h5py.File(path, "w") as f:
        inp = f.create_group("hydro/input")
        geo = f.create_group("hydro/geometry")
        data = f.create_group("hydro/data")
        inp["channel"] = np.array([(1, 1, 2, 3000.0, 0.0), (2, 2, 3, 3000.0, 0.0)],
                                  dtype=[("chan_no", "i4"), ("upnode", "i4"), ("downnode", "i4"), ("length", "f4"), ("dispersion", "f4")])
        inp["reservoir_vol"] = np.zeros(0, dtype=[("res_name", "S32"), ("elev", "f4"), ("area", "f4")])
        geo["reservoir_names"] = np.zeros(0, dtype="S32")
        geo["reservoir_node_connect"] = np.zeros(0, dtype=[("res_name", "S32"), ("ext_node_no", "i4")])
        geo["stage_boundaries"] = np.array([(3,)], dtype=[("ext_node_no", "i4")])
        geo["qext"] = np.array([(b"vernalis", 2, b"1"), (b"cvp", 2, b"2")],
                               dtype=[("name", "S32"), ("attached_obj_type", "i4"), ("attach_obj_name", "S32")])
        flow = np.zeros((n, 2, 2), dtype=np.float32)
        flow[:, 0, :], flow[:, 1, :] = 100.0, 60.0
        for name, arr in (("channel flow", flow), ("channel avg area", np.full((n, 2), 1000.0, dtype=np.float32)),
                          ("reservoir height", np.zeros((n, 0), dtype=np.float32)),
                          ("reservoir flow", np.zeros((n, 0), dtype=np.float32)),
                          ("qext flow", np.tile(np.array([100.0, -40.0], dtype=np.float32), (n, 1)))):
            ds = data.create_dataset(name, data=arr)
            ds.attrs["start_time"] = np.array([b"2000-04-17 00:00:00"])
            ds.attrs["interval"] = np.array([b"5min"])
    return t("2000-04-17")


def test_a_release_is_counted_where_it_leaves_in_quals_output_and_in_our_block(tmp_path, monkeypatch):
    import h5py

    from fdmr_plugins.dsm2 import qual_driver

    tf = tmp_path / "hydro.h5"
    t0 = _line_tidefile(tf)
    rel = history.Release("r1", t0 + 3600, 1)
    secs = [history.Section("cvp", flows=("cvp",)), history.Section("out", 2, 3), history.Section("back", 1, 1)]
    # QUAL's output: the release everywhere at once while it lasts (the sums' arithmetic, not the carrying).
    nq = 3 * 96 + 1
    c = np.zeros((nq, 1, 2, 2), dtype=np.float32)
    tq = t0 + 900 * np.arange(nq)
    c[(tq > rel.start) & (tq <= rel.start + 3600)] = history.CONC
    h5 = tmp_path / "qual.h5"
    with h5py.File(h5, "w") as f:
        f["output/constituent_names"] = np.array([b"r1"])
        f["output/channel_number"] = np.array([1, 2])
        f["output/reservoir_names"] = np.zeros(0, dtype="S32")
        ds = f.create_dataset("output/channel concentration", data=c)
        ds.attrs["start_time"], ds.attrs["interval"] = np.array([b"2000-04-17 00:00:00"]), np.array([b"15min"])
        f.create_dataset("output/reservoir concentration", data=np.zeros((nq, 1, 0), dtype=np.float32))
    shares, missing = history.qual_fluxes(tf, h5, secs, "vernalis", [rel], 0)
    s = shares["r1"]
    assert missing == [] and s["cvp"] / s["out"] == pytest.approx(40 / 60, rel=1e-3) and s["back"] == pytest.approx(-100.0, rel=0.2)
    # Our block carries it down the line: 40% to the pumps, 60% to the boundary.
    g = qual_driver.grid(tf, 100.0)
    times = g.t0 + g.dt * np.arange(3 * 288 + 1)
    src = qual_driver.Sources({"vernalis": np.array([history.CONC if rel.start < x <= rel.start + 3600 else 0.0 for x in times])}, {}, [])
    monkeypatch.setattr(qual_driver, "sources", lambda *a, **k: src)
    ours, missing, checks = history.ours_fluxes(tf, g, tmp_path / "unused.inp", "dsstool", secs, [rel], 0, 3 * 288)
    assert missing == []
    assert ours["r1"]["cvp"] == pytest.approx(40.0, abs=1.0) and ours["r1"]["out"] == pytest.approx(60.0, abs=1.0)
    assert ours["r1"]["back"] == pytest.approx(-100.0, abs=1.0)  # all of it went the other way past node 1
    assert abs(checks["r1"]["unaccounted"]) < 1e-6 * checks["r1"]["in"]


def test_the_check_finds_a_channel_moved_between_grids_and_dwrs_own_stations(tmp_path):
    from fdmr_plugins.dsm2 import qual_driver

    tf = tmp_path / "hydro.h5"
    _line_tidefile(tf)
    main = tmp_path / "qual_ec.inp"
    main.write_text("OUTPUT_CHANNEL\nNAME  CHAN_NO  DISTANCE  VARIABLE  INTERVAL  PERIOD_OP  FILE\n"
                    "rsac092  2  length  ec  15MIN  inst  out.dss\nEND\n", encoding="utf-8")
    g = qual_driver.grid(tf)
    exp = {"station": [
        {"name": "kept", "quantity": "ec", "channel": 1, "nodes": [1, 2]},
        {"name": "moved", "quantity": "ec", "channel": 2, "nodes": [2, 4]},  # placed by another grid's nodes
        {"name": "gone", "quantity": "ec", "channel": 9},
        {"name": "D22", "quantity": "ec", "output": "RSAC092"},  # DWR's own name, in any case
        {"name": "nowhere", "quantity": "ec"},
    ]}
    assert ex.station_problems(exp, g, main) == [
        "station moved: channel 2 joins nodes [2, 3], not [2, 4]",
        "station gone: no channel 9",
        "station nowhere: not one of QUAL's output stations",
    ]


def test_emmatons_stations_read_dwrs_own_station_and_channel_stations_carry_their_nodes():
    exp = next(e for e in ex.load(REGION, "experiments_history.toml") if e["name"] == "dutch-slough-barrier-1977")
    by = {s["name"]: s for s in exp["station"]}
    for name in ("D22", "USGS-652"):
        assert by[name].get("output") == "RSAC092" and "channel" not in by[name], name
    for s in exp["station"]:
        assert sum(1 for k in ("channel", "reservoir", "output") if s.get(k)) <= 1, s["name"]  # none: DWR's station by its name
        if s.get("channel") and s["quantity"] == "ec":
            assert len(s.get("nodes", [])) == 2, s["name"]  # so --check can tell a channel another grid moved


def test_a_channels_level_is_its_depth_over_its_bed(tmp_path):
    import h5py

    p = tmp_path / "t.h5"
    with h5py.File(p, "w") as f:
        f["hydro/geometry/channel_number"] = np.array([7, 9])
        f["hydro/geometry/channel_bottom"] = np.array([[-10.0, -20.0], [-12.0, -22.0]])  # (ends, channels), ft
        ds = f.create_dataset("hydro/data/channel stage", data=np.full((3, 2, 2), 25.0, dtype=np.float32))
        ds.attrs["start_time"], ds.attrs["interval"] = np.array([b"1977-09-27 00:00:00"]), np.array([b"5min"])
    t0, step, z = history.channel_levels(p, 9)
    assert t0 == t("1977-09-27") and step == 300 and z[0] == pytest.approx((25.0 - 21.0) * 0.3048)
    assert history.channel_levels(p, 8) is None


def test_the_side_by_side_reads_each_ways_results(tmp_path):
    spec = importlib.util.spec_from_file_location("hist", ROOT / "tools" / "validation" / "history" / "history_169_170.py")
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    exps = {e["name"]: {**e, "dir": str(REGION / "experiments" / e["name"])} for e in ex.load(REGION, h.FILE)}
    e = exps["mossdale-tracer-2000"]
    for sc in ("historical", "shifted-tide"):
        d = tmp_path / "hydro" / e["name"] / sc
        d.mkdir(parents=True)
        (d / "tracer.json").write_text(json.dumps({"qual": {"r20000417": {"cvp": 9.7}}, "ours": {"r20000417": {"cvp": 7.7}},
                                                   "ours_key": "prescribed"}))
    by = h.tracer_ways(tmp_path / "hydro", e, "hydro")
    out = h.tracer_table(e, ex.read_other_shares(Path(e["dir"]) / "fdm.csv"), by)
    assert out["against_fdm"]["qual on hydro"] == {"pairs": 2, "mean_abs_points": 0.8, "largest_points": 1.0}
    assert out["against_fdm"]["block prescribed on hydro"]["pairs"] == 2
    e = exps["dutch-slough-barrier-1977"]
    dsj = {"full-closure": 1500.0, "one-way-36": 1800.0, "one-way-9": 1700.0, "no-dutch-barrier": 2500.0}
    for sc, v in dsj.items():
        d = tmp_path / "ours" / e["name"] / sc
        d.mkdir(parents=True)
        (d / "daily.json").write_text(json.dumps({"DSJ/ec": {"1977-10-02": v}, "D15/ec/at": {"1977-10-04T10:00": 3000.0}}))
    by = h.ways(tmp_path / "ours", e, "ours")
    res = h.barrier_table(e, by, [{"station": "D15", "time": "1977-10-04T10:00", "quantity": "ec", "value": 2900.0}])
    eff = res["effect_at"]["qual on ours"]
    assert {sc: eff[sc]["DSJ"]["mean"] for sc in eff} == {"full-closure": 1000.0, "one-way-36": 700.0, "one-way-9": 800.0}
    assert res["summaries"]["qual on ours"][0]["scenarios"]["full-closure"] == pytest.approx(0.322 * 1500 - 112.5, abs=0.1)


def test_a_forced_runs_island_water_use_follows_the_sources_change_from_the_reference_year(tmp_path, monkeypatch):
    """#170: `less` names the source's column for the reference year's same
    days; the run's depletion is then the change, applied to DWR's own days."""
    (tmp_path / "daily.csv").write_text("time,GCD,GCD_2015\n1977-07-01,4352,4345\n1977-07-02,4400,4300\n",
                                        encoding="utf-8")
    exp = {"dir": str(tmp_path), "forcing": {"daily": "daily.csv", "reference_year": 2015,
                                             "depletion": {"column": "GCD", "less": "GCD_2015"}}}
    cfg = {"depletion": {"file": "DICUFILE", "use": ["DIV-FLOW"], "returns": ["DRAIN-FLOW"], "wetter": False}}
    got = {}
    monkeypatch.setattr(ex.study, "rewrite_config", lambda *a: None)
    monkeypatch.setattr(ex.study, "series_refs", lambda *a: [])
    monkeypatch.setattr(ex, "settings_for", lambda c, e, d=None: got.setdefault("dep", d))
    ex.forcing_live(cfg, exp, None, tmp_path / "run", t("1977-07-01"), t("1977-07-03"))
    dep = got["dep"]
    assert dep.relative and dep.days == {t("1977-07-01"): 7.0, t("1977-07-02"): 100.0}


def test_the_check_runs_our_solver_through_a_forced_year_and_says_when_it_ran_dry(tmp_path, monkeypatch):
    from fdmr_plugins.dsm2 import driver

    run = tmp_path / "run"
    run.mkdir()
    text = "ENVVAR\nNAME VALUE\nSTART_DATE 01APR1977\nSTART_TIME 0000\nEND_DATE 01OCT1977\nEND_TIME 0000\nEND\n"
    (run / "config.inp").write_text(text, encoding="utf-8")
    seen = []

    class Inputs:
        def scalar(self, name):
            return "5min"

    def drive(inputs, s0, n, tool):
        seen.append(s0)
        return s0

    def solve(d):
        if len(seen) == 2:  # the second segment runs dry after a day
            raise ValueError("step 288: channel 533 ran dry at point 2")

    monkeypatch.setattr(driver, "read", lambda p: Inputs())
    monkeypatch.setattr(driver, "drive", drive)
    monkeypatch.setattr(driver, "run", solve)
    s = study.RunSettings(study=tmp_path, replace=[], version="X", version_settings=[], reference_year=2015, tool="dsstool", hydro="hydro")
    said = ex.run_through(s, run, text, t("1977-04-01"), t("1977-10-01"), 60)
    # Segments start 3 days early: the second at 28 May; 288 steps of 5 minutes later is 29 May.
    assert len(seen) == 2 and said.startswith("FAILED at 29MAY19770000") and "channel 533" in said
    assert (run / "config.inp").read_text(encoding="utf-8") == text
    seen.clear()
    monkeypatch.setattr(driver, "run", lambda d: None)
    assert ex.run_through(s, run, text, t("1977-04-01"), t("1977-10-01"), 60).startswith("ran 4 segments")


def test_dwrs_2023_set_is_found_as_its_zip_unzips(tmp_path):
    """DWR's 2023.01 zip (installed 2 Dec 2026) unzips to
    dsm2_2023.01_historical_update/study_template/historical, its inputs two
    folders up. dsm2.toml's older_inputs and the experiments on that set must
    find its study there."""
    from fdmr_runner.delta import load as load_dsm2

    older = load_dsm2(REGION)["older_inputs"]
    top = tmp_path / "inputs" / older["inputs"] / "dsm2_2023.01_historical_update"
    study_dir = top / "study_template" / "historical"
    study_dir.mkdir(parents=True)
    (study_dir / "config.inp").write_text("ENVVAR\nNAME VALUE\nDSM2INPUTDIR ../../common_input\nEND\n", encoding="utf-8")
    (top / "common_input").mkdir()
    found = ex.find_study(tmp_path / "inputs" / older["inputs"], older["study"])
    assert found == study_dir and (found / "../../common_input").resolve() == (top / "common_input").resolve()
    doc = tomllib.loads((REGION / "experiments_history.toml").read_text(encoding="utf-8"))
    on_older = [e for e in doc["experiment"] if e.get("inputs") == older["inputs"]]
    assert on_older and all(e["study"] == older["study"] for e in on_older)
