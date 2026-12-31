"""Published-network scores never borrow future readings or a retry's receipt."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pytest
import tomllib
from fdmr_adapters.ispra import radar_samples
from fdmr_plugins import open_network
from fdmr_runner import tidal_scores as ts
from fdmr_runner.cycle import run
from fdmr_runner.writer import utc

ROOT = Path(__file__).resolve().parents[2]
H = ts.HOUR
D = ts.DAY
POINT = ts.Gauge("x", "Sample", "channel", "ioc", "boundary")


@pytest.fixture()
def db(tmp_path):
    (tmp_path / "store/ledger").mkdir(parents=True)
    with closing(ts.archive(tmp_path, "test")) as conn:
        yield conn


def test_only_visible_live_or_matching_receipt(db, tmp_path, monkeypatch):
    cycle = tmp_path / "publish/test/run.r2"
    cycle.mkdir(parents=True)
    index = {
        "region": "test",
        "now": 1,
        "publication_token": "abc",
        "cycle": "run.r2",
        "reaches": [{"id": "tidal", "now": 2}],
    }

    def write(**extra):
        (cycle / "index.json").write_text(json.dumps({**index, **extra}))

    write()
    with closing(sqlite3.connect(tmp_path / "store/ledger/test.sqlite")) as ledger:
        ledger.executescript("""CREATE TABLE cycles(cycle,kind,made);
          CREATE TABLE publication_receipts(cycle,kind,published);
          INSERT INTO publication_receipts VALUES(1,'live',10);
          INSERT INTO cycles VALUES(1,'live','{"publication_token":"other"}');""")
        assert not ts.capture(db, tmp_path, "test", [POINT], cycle)
        ledger.execute(
            "UPDATE cycles SET made=?", (json.dumps({"publication_token": "abc"}),)
        )
        ledger.commit()
        for kind in ("trial", "hindcast", "whatif"):
            write(**{kind: {}})
            assert not ts.capture(db, tmp_path, "test", [POINT], cycle)
        write()
        monkeypatch.setattr(ts, "predictions", lambda *args: {"x": [[900, 1.0]]})
        assert ts.capture(db, tmp_path, "test", [POINT], cycle)
        assert not ts.capture(db, tmp_path, "test", [POINT], cycle)
        assert db.execute("SELECT clock,proof FROM issues").fetchall() == [
            (10, "receipt")
        ]


def test_field_lookup_uses_name_downstream_and_later_only(tmp_path, monkeypatch):
    (tmp_path / "geometry").mkdir()
    (tmp_path / "geometry/tidal.json").write_text(
        json.dumps({"elements": [{"name": "other"}, {"name": "outlet"}]})
    )

    def read(folder, entry, axis, field, cols, clock):
        assert (field, cols, clock) == ("flow_down", [1], 900)
        return 0, 900, np.array([[1], [2], [np.nan], [4]])

    monkeypatch.setattr(ts.ledger, "series", read)
    g = ts.Gauge("f", "Flow", "outlet", "survey", "independent", "flow")
    assert ts.predictions(tmp_path, {"time": {}}, [g], 900) == {"f": [[2700, 4.0]]}
    with pytest.raises(ValueError, match="ambiguous"):
        ts.predictions(tmp_path, {"time": {}}, [POINT], 900)


def test_no_early_endpoints_for_change():
    g = ts.Gauge("x", "A", "B", "ioc", "regional", "change")
    modeled = {h * H: v for h, v in enumerate([0.0, 0.5, 0.75, 1.0, 1.5])}
    measured = {h * H: v for h, v in enumerate([2.0, 2.5, 3.0, 4.0, 4.5])}
    assert list(ts.pairs(g, modeled, measured, H, 0, 3 * H)) == [(3 * H, 25.0, 100.0)]


def test_no_recovery_in_standard_scores_or_duplicate_targets(db):
    t = D + 2 * H
    db.execute("INSERT INTO radar VALUES ('x',?,2.0)", (t,))
    for n, (hour, val, proof) in enumerate(
        [
            (21, 2.5, "receipt"),
            (22, 2.25, "current"),
            (23, 5.0, "recovered"),
            (2, 1.5, "receipt"),
        ]
    ):
        db.execute(
            "INSERT INTO issues VALUES(?,?,?,?,?,?,?)",
            (n, str(n), hour * H, hour * H, proof, "{}", json.dumps({"x": [[t, val]]})),
        )

    def scores(now):
        return ts.score(db, None, "test", now, [POINT])["stations"][0]["scores"]

    assert scores(t - 1)["short"] is None
    assert scores(t)["next_day"] is None
    result = scores(2 * D)
    assert result["short"]["n"] == 1
    assert result["short"]["rmse"] == 25.0
    assert result["recovered"]["rmse"] == 300.0
    assert result["medium"] is None
    assert result["long"]["rmse"] == 50
    assert result["next_day"]["latest"]["published"] == 22 * H
    assert scores(40 * D)["short"] is None


def test_radar_never_buckets_or_substitutes_another_sensor(db):
    row = {"stime": utc(900, "%Y-%m-%d %H:%M:%S"), "slevel": 1.0, "sensor": "rad"}
    rows = [
        row,
        {**row, "stime": "1970-01-01 00:15:01"},
        {**row, "sensor": "prs"},
        {**row, "slevel": "NaN"},
        {},
    ]
    assert list(radar_samples(rows, 0, 900)) == [(900, 1.0)]
    ts.refresh_radar(db, [POINT], 2 * D, lambda *args, **kwargs: rows)

    def outage(*args, **kwargs):
        raise TimeoutError()

    ts.refresh_radar(db, [POINT], 2 * D + 900, outage)
    assert ts.observations(db, None, POINT, 0, 1800) == {900: 1.0}


def test_station_identity_and_cycle_order(tmp_path):
    dirs = list((ROOT / "regions").glob("*/tidal_scores.toml"))
    assert {d.parent.name for d in dirs} == {
        "bosporus", "humboldt-bay", "mississippi-atchafalaya", "venice-lagoon",
        "ny-harbor", "columbia", "puget-sound", "rhine-meuse",
    }
    viewer = json.loads((ROOT / "ui/src/ui/review/stations.json").read_bytes())["tidal"]
    assert set(viewer) == {d.parent.name for d in dirs}
    for p in dirs:
        region = p.parent
        gauges = ts.gauges_for(region)
        cfg, net = open_network.load(region, "tidal")
        channels = net["channels"]
        stages = {j["stage"]["site"] for j in cfg["junctions"] if "stage" in j}
        for g in gauges:
            assert sum(c["id"] == g.channel for c in channels) == 1
            if g.section is not None:
                locations = [s for s in cfg["stations"] if s["site"] == g.site]
                assert locations and g.datum == net["datum"] == viewer[region.name]["sectionDatum"]
                assert (g.source, g.datum, g.qualifier) in {
                    ("rws", "NAP", None), ("noaa-tides", "NAVD88", "NAVD")}
                for station in locations:
                    ci, ix = open_network.place(channels, station)
                    assert (channels[ci]["id"], ix) == (g.channel, g.section)
                    assert (g.site in stages) == (g.role == "boundary")
                    assert bool(station.get("held_out")) == (g.role == "independent")
            if g.measure == "flow":
                station = next(s for s in cfg["stations"] if s["site"] == g.site)
                assert station["held_out"] and g.site not in stages
                ci, ix = open_network.place(channels, station)
                assert (
                    channels[ci]["id"] == g.channel
                    and ix == len(channels[ci]["sections"]) - 1
                )
            elif g.role == "boundary":
                meta = tomllib.loads(
                    (region / "region.toml").read_text(encoding="utf8")
                )
                assert any(
                    s["site"] in stages
                    and (
                        s["site"] == g.site
                        or s.get("ioc_code") == g.site
                        and s.get("lag_s") == 0
                    )
                    for s in meta["stations"]
                )
        plan = run("hourly", region, tmp_path, "python", 1, plan=True).planned
        assert [step for step, args in plan][-2:] == ["publish", "tidal-scores"]
