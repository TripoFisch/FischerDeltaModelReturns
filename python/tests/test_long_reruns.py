"""The long reruns (tools/validation/long_reruns, #132): the plan, the chunks'
bookkeeping and the scoring, on made-up series."""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

TOOL = Path(__file__).resolve().parents[2] / "tools" / "validation" / "long_reruns"
sys.path.insert(0, str(TOOL))

import rerun  # noqa: E402
import score  # noqa: E402

from fdmr_store import Store, Value  # noqa: E402


def test_the_plan_covers_every_class_and_its_stations_are_read_one_way():
    plan = rerun.load_plan()
    ran = [c for c in plan["chunk"] if c.get("inputs") != "older"]
    assert {c["class"].split("/")[0] for c in ran} == {"W", "AN", "BN", "D", "C"}
    assert len({c["name"] for c in plan["chunk"]}) == len(plan["chunk"])
    for c in plan["chunk"]:
        assert rerun.midnight(c["from"]) < rerun.midnight(c["to"])
    for st in plan["station"]:
        assert st["quantity"] in ("flow", "stage", "ec")
        assert bool(st.get("output")) != bool(st.get("channel")), st["name"]
    keys = [rerun.series_key(st) for st in plan["station"]]
    assert len(keys) == len(set(keys))
    for ev in plan["event"]:
        a, b = rerun.midnight(ev["from"]), rerun.midnight(ev["to"])
        assert any(rerun.midnight(c["from"]) <= a and b <= rerun.midnight(c["to"]) for c in ran), ev["name"]


def test_the_spin_up_stops_at_the_input_sets_first_day():
    plan = {"spin_up_days": 120, "inputs_reach": "2014-09-01"}
    start, a, b = rerun.run_span(plan, {"from": "2015-01-01", "to": "2015-10-01"})
    assert (a - start) // rerun.DAY == 120
    start, a, _ = rerun.run_span(plan, {"from": "2014-10-01", "to": "2015-10-01"})
    assert start == rerun.midnight("2014-09-01")
    start, a, _ = rerun.run_span(plan, {"from": "2010-10-01", "to": "2011-10-01", "inputs": "older"})
    assert (a - start) // rerun.DAY == 120


def test_chunks_done_are_not_run_again(tmp_path):
    plan = {"chunk": [{"name": "a"}, {"name": "b"}, {"name": "c"}]}
    (tmp_path / "b").mkdir()
    (tmp_path / "b" / "run.json").write_text("{}")
    assert [c["name"] for c in rerun.todo(plan, tmp_path, None, False)] == ["a", "c"]
    assert [c["name"] for c in rerun.todo(plan, tmp_path, ["b", "c"], True)] == ["b", "c"]
    with pytest.raises(SystemExit):
        rerun.todo(plan, tmp_path, ["zz"], False)


def test_a_channel_is_read_at_its_distance_between_its_ends():
    ends = np.array([[1.0, 3.0], [2.0, 6.0]])
    assert rerun.at_distance(ends, 1000.0, 250.0).tolist() == [1.5, 3.0]
    assert rerun.at_distance(ends, 1000.0, None).tolist() == [2.0, 4.0]
    assert rerun.at_distance(ends, 1000.0, 5000.0).tolist() == [3.0, 6.0]
    got = rerun.on_grid(1000, 300, np.arange(10.0), 1600, 4, 900)
    assert got[:2].tolist() == [2.0, 5.0] and np.isnan(got[3])


def test_readings_are_put_on_the_steps_across_short_gaps_only():
    t = np.array([0, 900, 3600, 3600 * 4])
    v = np.array([0.0, 1.0, 4.0, 16.0])
    got = score.on_steps(t, v, 0, 900, 17)
    assert got[0] == 0.0 and got[1] == 1.0 and got[2] == pytest.approx(2.0)
    assert np.isnan(got[5])  # between 3600 and 14400: three hours apart
    assert got[16] == 16.0


def test_climatology_leaves_the_scored_year_out():
    by_year = {"y1": {100: 1.0}, "y2": {100 + 365: 3.0}, "y3": {100 + 730: 5.0}}
    clim = score.climatology(by_year, "y1")
    assert clim[score.day_of_year(100)] == pytest.approx(4.0)


def _plan():
    return {"step_s": 900, "spin_up_days": 120,
            "chunk": [{"name": "wy1", "from": "2017-01-01", "to": "2017-02-01", "class": "W/W"},
                      {"name": "wy2", "from": "2018-01-01", "to": "2018-02-01", "class": "C/C"},
                      {"name": "wyold", "from": "2010-01-01", "to": "2010-02-01", "class": "W/W", "inputs": "older"}],
            "event": [{"name": "flood", "kind": "flood", "from": "2017-01-10", "to": "2017-01-20"}],
            "station": [{"name": "Tide", "quantity": "stage", "source": "cdec", "site": "AAA", "parameter": "gage_height", "channel": 1},
                        {"name": "Flow", "quantity": "flow", "source": "usgs", "site": "1", "parameter": "discharge", "channel": 2},
                        {"name": "Salt", "quantity": "ec", "source": "cdec", "site": "BBB", "parameter": "specific_conductance", "channel": 3}]}


def test_score_reads_the_chunks_and_the_gauges(tmp_path):
    plan = _plan()
    store = Store()
    m2 = 2 * math.pi / (12.4206012 * 3600)
    for c in plan["chunk"][:2]:
        t0, t1 = rerun.midnight(c["from"]), rerun.midnight(c["to"])
        t = np.arange(t0, t1, 900)
        stage_obs = 1.0 + 0.8 * np.cos(m2 * t)
        flow_obs = 100 + 2000 * np.cos(m2 * t)
        ec_obs = 500 + 100 * np.cos(m2 * t) + 0.0001 * (t - t0)
        late = 15 * 60  # the model's tide 15 minutes late, its datum 0.3 m higher
        model = {"stage:cdec:AAA": 0.3 + 1.0 + 0.72 * np.cos(m2 * (t - late)),
                 "flow:usgs:1": 90 + 2000 * np.cos(m2 * (t - late)),
                 "ec:cdec:BBB": 520 + 100 * np.cos(m2 * t) + 0.0001 * (t - t0)}
        out = tmp_path / "out" / c["name"]
        out.mkdir(parents=True)
        np.savez_compressed(out / "series.npz", t0=np.int64(t0), step_s=np.int64(900),
                            **{k: v.astype(np.float32) for k, v in model.items()})
        (out / "run.json").write_text(json.dumps({"inputs": "x", "spin_up_days": 120, "hydro_s": 1, "qual_s": 1, "total_s": 2,
                                                  "stations_missing": []}))
        store.put_values("cdec", "AAA", "gage_height", "m", [Value(int(a), float(b)) for a, b in zip(t, stage_obs)])
        store.put_values("usgs", "1", "discharge", "m3/s", [Value(int(a), float(b)) for a, b in zip(t, flow_obs)])
        hourly = slice(None, None, 4)  # CDEC's hourly EC: drawn between readings
        store.put_values("cdec", "BBB", "specific_conductance", "uS/cm", [Value(int(a), float(b)) for a, b in zip(t[hourly], ec_obs[hourly])])
    res = score.score(tmp_path / "out", store, plan)
    assert [c["chunk"] for c in res["chunks"]] == ["wy1", "wy2"]
    assert res["not_run"][0]["chunk"] == "wyold" and "older" in res["not_run"][0]["why"]
    y = {(r["station"], r["chunk"]): r for r in res["by_year"]}
    st = y[("Tide", "wy1")]
    assert st["datum_offset_m"] == pytest.approx(0.3, abs=0.01)
    assert abs(st["raw"]["bias"]) < 1e-3
    assert st["timing_min"] == pytest.approx(15, abs=1)
    assert st["tides"]["M2"]["amplitude_ratio"] == pytest.approx(0.9, abs=0.01)
    assert st["tides"]["M2"]["phase_error_min"] == pytest.approx(15, abs=1)
    assert st["tidal_range"]["bias"] == pytest.approx(-0.16, abs=0.02)
    fl = y[("Flow", "wy1")]
    assert fl["filtered"]["bias"] == pytest.approx(-10, abs=1)
    assert fl["daily"]["bias"] == pytest.approx(-10, abs=1)
    assert fl["daily"]["climatology_years"] == 1
    ec = y[("Salt", "wy2")]
    assert ec["raw"]["bias"] == pytest.approx(20, abs=0.5)
    assert ec["raw"]["n"] > 2900  # hourly readings drawn onto every step
    pooled = {p["station"]: p for p in res["pooled"]}
    assert pooled["Tide"]["years"] == 2 and pooled["Tide"]["m2_amplitude_ratio_median"] == pytest.approx(0.9, abs=0.01)
    assert {(e["event"], e["station"]) for e in res["events"]} == {("flood", "Tide"), ("flood", "Flow"), ("flood", "Salt")}
    assert {b["class"] for b in res["by_class"]} == {"W", "C"}
    json.dumps(res, allow_nan=False)


def test_channels_are_read_from_the_tidefile_and_quals_output_at_their_distances(tmp_path):
    h5py = pytest.importorskip("h5py")
    tide, qual = tmp_path / "run.h5", tmp_path / "qual_ec.h5"
    rec = 8
    with h5py.File(tide, "w") as f:
        f["hydro/geometry/channel_number"] = np.array([5, 7, 9])
        f["hydro/input/channel"] = np.array([(1000.0,), (2000.0,), (4000.0,)], dtype=[("length", "f8")])
        f["hydro/geometry/channel_bottom"] = np.array([[-10.0, -20.0, -30.0], [-12.0, -22.0, -32.0]])  # (2 ends, channels), ft
        stage = np.zeros((rec, 3, 2), dtype=np.float32)
        stage[:, :, 0], stage[:, :, 1] = 12.0, 14.0  # depth over the bed, ft
        flow = np.ones((rec, 3, 2), dtype=np.float32) * np.array([0.0, 100.0, 0.0])[None, :, None]
        for name, v in (("channel stage", stage), ("channel flow", flow)):
            d = f.create_dataset(f"hydro/data/{name}", data=v)
            d.attrs["start_time"] = [b"2017-01-01 00:00:00"]
            d.attrs["interval"] = [b"15min"]
    with h5py.File(qual, "w") as f:
        f["output/constituent_names"] = np.array([b"ec"])
        f["output/channel_number"] = np.array([9, 7])
        c = np.zeros((rec, 1, 2, 2))
        c[:, 0, 1, 0], c[:, 0, 1, 1] = 100.0, 300.0  # channel 7: 100 upstream, 300 downstream
        d = f.create_dataset("output/channel concentration", data=c)
        d.attrs["start_time"] = [b"2017-01-01 00:00:00"]
        d.attrs["interval"] = [b"15min"]
    t0, step, ends, lengths = rerun.channel_ends(tide, "channel stage", [7, 5])
    assert step == 900 and t0 == rerun.midnight("2017-01-01") and lengths == {7: 2000.0, 5: 1000.0}
    assert ends[7][0].tolist() == pytest.approx([(12 - 20) * 0.3048, (14 - 22) * 0.3048])
    _, _, flows, _ = rerun.channel_ends(tide, "channel flow", [7])
    assert flows[7][0, 0] == pytest.approx(100 * 0.3048**3)
    _, _, ec, ln = rerun.channel_ends(tide, qual, [7, 11], "ec")
    assert set(ec) == {7} and rerun.at_distance(ec[7], ln[7], 500.0)[0] == pytest.approx(150.0)
