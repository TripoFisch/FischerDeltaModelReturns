"""The what-ifs' emulator (#193): reading a DSM2 run, the antecedent-outflow
salt law, its fit, the hold-out check and a what-if's answer."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import h5py
import numpy as np
import pytest

from fdmr_adapters.units import CFS
from fdmr_runner import emulator
from fdmr_store import Store, Value

REGIONS = Path(__file__).resolve().parents[2] / "regions"
DAY = 86_400
PST = 8 * 3600

CFG_TOML = """
spinup_days = 10
min_hours = 18
pull = "exports"
[sea]
site = "SEA"
channel = 1
[tide]
channel = 1
[[river]]
id = "north"
channel = 5
[[river]]
id = "south"
channel = 6
[[flows]]
id = "north"
names = ["up"]
[[flows]]
id = "exports"
kind = "withdrawal"
names = ["pump"]
[[release]]
reach = "upper"
flow = "north"
travel_days = 2
[x2]
threshold = 2640.0
sites = [{ site = "SEA", km = 50 }, { site = "A", km = 60 }, { site = "B", km = 75 }]
[[station]]
site = "A"
name = "Near"
channel = 2
[[station]]
site = "B"
name = "Far"
channel = 3
"""
CFG = __import__("tomllib").loads(CFG_TOML)
TRUE = {"A": [2.0, 1.0, 0.7, 0.4, 0.2, 800.0], "B": [8.0, 0.8, 0.4, 0.3, 0.5, 1500.0]}
SKILLED = {"stations": {"typical": {"A": {"nse": 0.95, "rmse": 40.0}, "B": {"nse": 0.9, "rmse": 90.0}}}, "x2": {"typical": {"rmse_km": 1.3}}}


def forcing(days: int, seed: int, scale: float = 1.0) -> dict:
    rng = np.random.default_rng(seed)
    t = np.arange(days)
    up = scale * (400 + 300 * np.sin(2 * np.pi * t / 120 + seed) + 60 * rng.standard_normal(days)).clip(60)
    pump = -(80 + 40 * np.sin(2 * np.pi * t / 40)).clip(0)
    use = -30.0 * np.ones(days)
    return {"up": up, "pump": pump, "use": use, "q_net": up + pump + use,
            "ec_sea": 18000 + 2000 * np.sin(2 * np.pi * t / 365), "ec_north": 150 + 20 * np.sin(t / 9),
            "ec_south": 600 + 200 * np.sin(t / 30), "tide_range": 1.2 + 0.3 * np.sin(2 * np.pi * t / 14.77)}


def truth(f: dict, r0: float = 1.2) -> dict:
    F = {"q_net": f["q_net"], "q_north": f["up"], "q_exports": f["pump"], "ec_sea": f["ec_sea"],
         "ec_north": f["ec_north"], "ec_south": f["ec_south"], "tide_range": f["tide_range"]}
    return {s: emulator.station_ec(np.array(th), F, CFG, r0) for s, th in TRUE.items()}


def write_run(folder: Path, start: str, days: int, seed: int, scale: float = 1.0) -> dict:
    """A run folder in DSM2's layout: config.inp, the tidefile (hourly records) and QUAL's EC."""
    f = forcing(days, seed, scale)
    ec = truth(f)
    folder.mkdir(parents=True)
    (folder / "output").mkdir()
    (folder / "config.inp").write_text("ENVVAR\nNAME VALUE\nDSM2MODIFIER  synth\nEND\n")
    hours = days * 24
    per_day = lambda x: np.repeat(np.asarray(x, dtype=float), 24)  # noqa: E731
    qdt = np.dtype([("name", "S32"), ("attach_obj_name", "S32"), ("attached_obj_type", "i4"), ("attached_obj_no", "i4")])
    chans = [1, 2, 3, 5, 6]
    with h5py.File(folder / "output" / "synth.h5", "w") as h:
        h["hydro/geometry/qext"] = np.array([(b"up", b"", 1, 1), (b"pump", b"", 1, 2), (b"dicu_div_9", b"", 1, 3)], dtype=qdt)
        q = np.stack([per_day(f["up"]), per_day(f["pump"]), per_day(f["use"])], axis=1) / CFS
        ds = h.create_dataset("hydro/data/qext flow", data=q.astype(np.float32))
        ds.attrs["start_time"] = [start.encode()]
        ds.attrs["interval"] = [b"1hour"]
        h["hydro/geometry/channel_number"] = np.array(chans)
        h["hydro/geometry/channel_bottom"] = np.zeros((2, len(chans)))
        tt = np.arange(hours)
        rng = per_day(f["tide_range"])
        z = (0.5 * rng * np.cos(2 * np.pi * tt / 12.42)) / 0.3048  # feet
        stage = np.repeat(z[:, None, None], len(chans), axis=1).repeat(2, axis=2)
        st = h.create_dataset("hydro/data/channel stage", data=stage.astype(np.float32))
        st.attrs["start_time"] = [start.encode()]
        st.attrs["interval"] = [b"1hour"]
    with h5py.File(folder / "output" / "qual_ec.h5", "w") as h:
        h["output/constituent_names"] = np.array([b"ec"])
        h["output/channel_number"] = np.array(chans)
        cols = [f["ec_sea"], ec["A"], ec["B"], f["ec_north"], f["ec_south"]]
        c = np.stack([per_day(x) for x in cols], axis=1)
        data = np.repeat(c[:, None, :, None], 2, axis=3)
        ds = h.create_dataset("output/channel concentration", data=data.astype(np.float32))
        ds.attrs["start_time"] = [start.encode()]
        ds.attrs["interval"] = [b"1hour"]
    return {"forcing": f, "ec": ec}


def test_antecedent_is_the_exact_solution_and_settles_on_a_steady_flow():
    g = emulator.antecedent(np.full(400, 500.0), 2000.0, 100.0)
    assert g[-1] == pytest.approx(500.0, rel=1e-6)
    # One day's closed form against a fine Euler step of dG/dt = (Q - G) G / beta.
    G, Q, beta = 300.0, 800.0, 1500.0
    for _ in range(100_000):
        G += (Q - G) * G / beta / 100_000
    assert emulator.antecedent(np.array([800.0]), 1500.0, 300.0)[0] == pytest.approx(G, rel=1e-4)
    # No outflow: G only falls, and never to nought.
    g0 = emulator.antecedent(np.zeros(50), 200.0, 400.0)
    assert np.all(np.diff(g0) < 0) and g0[-1] >= emulator.G_MIN
    assert emulator.antecedent(np.full(30, -300.0), 100.0, 50.0)[-1] == emulator.G_MIN


def test_the_salt_law_is_a_mixture_and_more_outflow_is_never_saltier():
    f = forcing(200, 3)
    F = {"q_net": f["q_net"], "q_exports": f["pump"], "ec_sea": f["ec_sea"], "ec_north": f["ec_north"],
         "ec_south": f["ec_south"], "tide_range": f["tide_range"]}
    th = np.array(TRUE["B"])
    ec = emulator.station_ec(th, F, CFG, 1.2)
    lo, hi = np.minimum(f["ec_north"], f["ec_south"]), f["ec_sea"]
    assert np.all(ec >= lo - 1e-9) and np.all(ec <= hi + 1e-9)
    wetter = dict(F, q_net=F["q_net"] + 200.0)
    assert np.all(emulator.station_ec(th, wetter, CFG, 1.2) <= ec + 1e-9)


def test_read_run_gives_the_runs_own_balance(tmp_path):
    w = write_run(tmp_path / "r1", "2026-01-01 00:00:00", 60, seed=1)
    run = emulator.read_run(tmp_path / "r1", CFG)
    assert run["days"] == 60
    assert run["first_day"] == (datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()) // DAY
    f = w["forcing"]
    # The net flow is every external flow, the island's use included, not the groups' sum.
    assert run["forcing"]["q_net"] == pytest.approx(f["up"] + f["pump"] + f["use"], rel=1e-4)
    assert run["forcing"]["q_exports"] == pytest.approx(f["pump"], rel=1e-4)
    assert run["forcing"]["tide_range"] == pytest.approx(f["tide_range"], rel=2e-2)
    assert run["ec"]["A"] == pytest.approx(w["ec"]["A"], rel=1e-4)


def runs(tmp_path) -> list[dict]:
    out = []
    for k, (start, seed, scale) in enumerate([("2015-01-01 00:00:00", 1, 0.6), ("2018-01-01 00:00:00", 2, 1.0),
                                              ("2023-01-01 00:00:00", 3, 1.5)]):
        write_run(tmp_path / f"run{k}", start, 150, seed, scale)
        r = emulator.read_run(tmp_path / f"run{k}", CFG)
        r["group"] = emulator.group_of(r, [])
        out.append(r)
    return out


def test_fit_recovers_the_stations_and_the_hold_out_check_scores_each_year(tmp_path):
    rs = runs(tmp_path)
    assert [r["group"] for r in rs] == ["2015", "2018", "2023"]
    model = emulator.train(rs, CFG)
    for s in model["stations"]:
        assert s["log_rmse"] < 0.02, s
    sk = emulator.evaluate(rs, CFG)
    assert sk["groups"] == ["2015", "2018", "2023"]
    assert {h["group"] for h in sk["held_out"]} == {"2015", "2018", "2023"}
    for h in sk["held_out"]:
        assert h["stations"]["B"]["nse"] > 0.9, h
    pooled = {**sk["stations"]["typical"], **sk["stations"]["extremes"]}
    assert pooled["A"]["n"] > 0
    assert sk["x2"]["typical"]["n"] + sk["x2"]["extremes"]["n"] > 0
    # The wet year lies beyond the others' range: its days are counted as extremes.
    wet = next(h for h in sk["held_out"] if h["group"] == "2023")
    assert any(o["input"].startswith("q_net") for o in wet["outside_envelope"])


def test_a_what_if_moves_the_models_own_ec_by_the_emulators_change(tmp_path):
    rs = runs(tmp_path)
    model = emulator.train(rs, CFG)
    base = rs[1]
    d0 = base["first_day"] + 100
    start = d0 * DAY + PST
    more = emulator.predict(model, base, CFG, [{"flow": "north", "add_m3s": 150.0, "from": start, "to": start + 20 * DAY}], SKILLED)
    assert more["changed_days"] == 20
    assert more["inside_envelope"], more["outside_envelope"]
    a = more["stations"]["B"]
    assert all(w <= m + 0.06 for m, w in zip(a["model"], a["whatif"]))  # the answer is to 0.1 uS/cm
    assert a["whatif"][:3] == pytest.approx(a["model"][:3], abs=0.06)  # the days before the change are the model's own
    xs = [(m, w) for m, w in zip(more["x2"]["model"], more["x2"]["whatif"]) if m is not None and w is not None]
    assert xs and all(w <= m + 1e-6 for m, w in xs) and any(w < m - 0.1 for m, w in xs)
    # More pumping: a withdrawal, so less outflow.
    pump = emulator.predict(model, base, CFG, [{"flow": "exports", "add_m3s": 100.0, "from": start, "to": None}], SKILLED)
    assert pump["net_flow"]["whatif"][-1] == pytest.approx(pump["net_flow"]["model"][-1] - 100.0, abs=0.2)
    # A change far beyond the training: said so, and deferred.
    far = emulator.predict(model, base, CFG, [{"flow": "north", "add_m3s": 5000.0, "from": start, "to": None}], SKILLED)
    assert not far["inside_envelope"] and "defer" in far
    assert more["skill"]["x2_rmse_km"] == 1.3 and more["low_skill"] == []


def test_a_station_without_the_skill_gets_no_answer(tmp_path):
    rs = runs(tmp_path)
    model = emulator.train(rs, CFG)
    base = rs[1]
    start = (base["first_day"] + 100) * DAY + PST
    ask = [{"flow": "north", "add_m3s": 150.0, "from": start, "to": start + 20 * DAY}]
    weak = {**SKILLED, "stations": {"typical": {"A": {"nse": 0.95, "rmse": 40.0}, "B": {"nse": 0.2, "rmse": 300.0}}}}
    res = emulator.predict(model, base, CFG, ask, weak)
    assert list(res["stations"]) == ["A"] and res["skill"]["stations"]["A"]["nse"] == 0.95
    assert res["low_skill"] == [{"site": "B", "name": "Far", "nse": 0.2}]
    # B is one of X2's sites, so X2 with the what-if is not placed either; the model's own X2 still is.
    assert res["x2_low_skill"] == ["B"] and all(w is None for w in res["x2"]["whatif"])
    assert any(m is not None for m in res["x2"]["model"])
    # The floor is the region's to set.
    assert list(emulator.predict(model, base, {**CFG, "min_nse": 0.1}, ask, weak)["stations"]) == ["A", "B"]
    # Not yet scored: nothing is answered, and it says so.
    none = emulator.predict(model, base, CFG, ask)
    assert none["stations"] == {} and not none["skill"]["scored"] and [r["site"] for r in none["low_skill"]] == ["A", "B"]


def test_flow_changes_from_the_editors_edits(tmp_path):
    region = tmp_path / "region"
    region.mkdir()
    (region / "region.toml").write_text(
        'id = "t"\nname = "T"\ntimezone = "UTC"\ngauge_source = "usgs"\n'
        '[[reaches]]\nid = "upper"\nkind = "river-routing"\nname = "Upper"\n'
        '[[gauges]]\nreach = "upper"\nsite = "111"\nname = "Below the dam"\nrole = "release"\n', encoding="utf-8")
    store = Store()
    t = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())
    store.put_values("usgs", "111", "discharge", "m3/s", [Value(t - 3600 * k, 200.0) for k in range(1, 30)])
    spec = {"edits": [{"change": "dam-release", "reach": "upper", "flow_m3s": 350.0, "from": "2026-12-01T00:00Z", "to": "2026-12-05T00:00Z"},
                      {"change": "levee-breach", "island": "x", "at": "2026-12-02T00:00Z"},
                      {"change": "dam-release", "reach": "nowhere", "flow_m3s": 1.0, "from": "2026-12-01T00:00Z"}],
            "changes": [{"flow": "exports", "add_m3s": -40, "from": "2026-12-03T00:00Z"}]}
    ch, notes = emulator.flow_changes(CFG, spec, store, region)
    rel = next(c for c in ch if c["flow"] == "north")
    assert rel["add_m3s"] == pytest.approx(150.0)
    assert rel["from"] == t + 2 * DAY and rel["to"] == t + 6 * DAY
    assert any(c["flow"] == "exports" and c["to"] is None for c in ch)
    made = {n["edit"]: n["made"] for n in notes}
    assert made["levee-breach x"] is False and made["dam-release nowhere"] is False


def test_the_command_line_builds_trains_evaluates_and_answers(tmp_path, capsys):
    region = tmp_path / "region"
    region.mkdir()
    (region / "emulator.toml").write_text(CFG_TOML, encoding="utf-8")
    for k, (start, seed) in enumerate([("2015-01-01 00:00:00", 1), ("2018-01-01 00:00:00", 2)]):
        write_run(tmp_path / "runs" / f"2026010{k}T0000Z", start, 120, seed)
    out, pub = tmp_path / "emu", tmp_path / "validation"
    dirs = [str(p) for p in sorted((tmp_path / "runs").iterdir())]
    assert emulator.main(["build", str(region), str(out), *dirs, "--group", "dry=*20260100*"]) == 0
    tr = json.loads((out / "training.json").read_text())
    assert [r["group"] for r in tr["runs"]] == ["dry", "2018"]
    assert emulator.main(["train", str(region), str(out)]) == 0
    assert emulator.main(["evaluate", str(region), str(out), "--publish", str(pub)]) == 0
    sk = json.loads((pub / "emulator.json").read_text())
    assert sk["groups"] == ["2018", "dry"] and "envelope" in sk and sk["stations_named"]["A"] == "Near"
    spec = tmp_path / "w.json"
    spec.write_text(json.dumps({"changes": [{"flow": "north", "add_m3s": 100, "from": "2018-03-01T00:00Z"}]}))
    capsys.readouterr()
    assert emulator.main(["predict", str(region), str(out), str(spec), "--runs", str(tmp_path / "runs")]) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["run"] == "20260101T0000Z" and res["changed_days"] > 0
    assert res["skill"]["scored"] and set(res["stations"]) | {r["site"] for r in res["low_skill"]} == {"A", "B"}
    assert (out / "baselines" / "20260101T0000Z.json").exists()


def test_build_keeps_saved_runs_and_refreshes_by_name(tmp_path, capsys):
    region = tmp_path / "region"
    region.mkdir()
    (region / "emulator.toml").write_text(CFG_TOML, encoding="utf-8")
    old, fresh, out = tmp_path / "old", tmp_path / "fresh", tmp_path / "emu"
    write_run(old, "2015-01-01 00:00:00", 20, 1)
    assert emulator.main(["build", str(region), str(out), str(old), "--group", "dry=old"]) == 0
    saved = json.loads((out / "training.json").read_text())["runs"][0]
    old.rename(tmp_path / "archived")
    write_run(fresh, "2023-01-01 00:00:00", 20, 2)
    capsys.readouterr()
    assert emulator.main(["build", str(region), str(out), str(old), str(fresh)]) == 0
    rows = json.loads((out / "training.json").read_text())["runs"]
    assert rows[0] == saved
    assert [r["name"] for r in rows] == ["old", "fresh"]
    assert "old: kept" in capsys.readouterr().out
    write_run(old, "2018-01-01 00:00:00", 25, 3)
    assert emulator.main(["build", str(region), str(out), str(old), str(old)]) == 0
    rows = json.loads((out / "training.json").read_text())["runs"]
    assert [r["name"] for r in rows] == ["old", "fresh"]
    assert rows[0]["days"] == 25 and rows[0]["group"] == "2018"


def test_build_drop_is_repeatable_and_wins_over_supplied_folders(tmp_path):
    region = tmp_path / "region"
    region.mkdir()
    (region / "emulator.toml").write_text(CFG_TOML, encoding="utf-8")
    out = tmp_path / "emu"
    dirs = [tmp_path / name for name in ("a", "b", "c")]
    for d in dirs:
        write_run(d, "2015-01-01 00:00:00", 20, 1)
    assert emulator.main(["build", str(region), str(out), *map(str, dirs)]) == 0
    assert emulator.main(["build", str(region), str(out), str(dirs[0]), "--drop", "a", "--drop", "b"]) == 0
    assert [r["name"] for r in json.loads((out / "training.json").read_text())["runs"]] == ["c"]
    assert emulator.main(["build", str(region), str(out), "--drop", "c"]) == 1
    assert json.loads((out / "training.json").read_text())["runs"] == []


def test_the_regions_emulator_names_what_it_uses():
    import tomllib

    cfg = emulator.load(REGIONS / "sf-bay-delta")
    region = tomllib.loads((REGIONS / "sf-bay-delta" / "region.toml").read_text(encoding="utf-8"))
    groups = {g["id"] for g in cfg["flows"]}
    assert cfg["pull"] in groups and len(cfg["river"]) >= 2
    reaches = {r["id"] for r in region["reaches"]}
    releases = {g["reach"] for g in region["gauges"] if g.get("role") == "release"}
    for r in cfg["release"]:
        assert r["flow"] in groups and r["reach"] in reaches and r["reach"] in releases, r
    sites = {s["site"] for s in cfg["station"]} | {cfg["sea"]["site"]}
    assert all(s["site"] in sites for s in cfg["x2"]["sites"])
    assert len({s["site"] for s in cfg["station"]}) == len(cfg["station"])


def test_the_what_ifs_endpoint_answers_at_once_for_the_owner(tmp_path):
    import threading
    import urllib.error
    import urllib.request

    from fdmr_runner import whatif

    code, data = tmp_path / "code", tmp_path / "data"
    (code / "regions" / "t").mkdir(parents=True)
    (code / "regions" / "t" / "emulator.toml").write_text(CFG_TOML, encoding="utf-8")
    write_run(data / "delta" / "t" / "runs" / "20260101T0000Z", "2018-01-01 00:00:00", 120, 2)
    rs = runs(tmp_path / "train")
    emulator._write(data / "emulator" / "t" / "model.json", emulator.train(rs, CFG))
    key_file = tmp_path / "key"
    key = whatif.new_key(key_file)
    srv = whatif.server("127.0.0.1", 0, tmp_path / "jobs", key_file, {"t"}, code, data)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/whatif/quick"

    def post(path, body, k=key):
        req = urllib.request.Request(f"{url}/{path}", data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {k}"} if k else {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")

    try:
        ask = {"changes": [{"flow": "north", "add_m3s": 100, "from": "2018-03-01T00:00Z"}]}
        assert post("t", ask, None)[0] == 401
        assert post("nowhere", ask)[0] == 404
        st, body = post("t", ask)
        assert st == 200 and body["run"] == "20260101T0000Z" and body["changed_days"] > 0 and "x2" in body
        assert not body["skill"]["scored"] and body["stations"] == {}  # not scored yet: said so, nothing answered
        emulator._write(data / "emulator" / "t" / "skill.json", SKILLED)
        st, body = post("t", ask)
        assert st == 200 and set(body["stations"]) == {"A", "B"} and body["skill"]["x2_rmse_km"] == 1.3
        st, body = post("t", {"edits": [{"change": "levee-breach", "island": "x", "at": "2018-03-01T00:00Z"}]})
        assert st == 409 and "full model" in body["error"]
        assert not (tmp_path / "jobs").exists() or not any((tmp_path / "jobs").iterdir())  # nothing queued
    finally:
        srv.shutdown()
