"""UTC daily scores share exactly the same pairs as the lead band totals."""

import json
import sqlite3

import pytest
from fdmr_runner import tidal_scores as ts

D, H = ts.DAY, ts.HOUR


def test_history_requires_actual_publication_and_preserves_totals(tmp_path):
    (tmp_path / "store").mkdir()
    g = ts.Gauge("x", "Gauge", "reach", "ioc", "regional")
    db = ts.archive(tmp_path, "sample")
    now = 40 * D + 3 * H
    with db:
        for h in (-1, 0, 1, 2, 3, 4):
            db.execute("INSERT INTO radar VALUES ('x',?,2)", (40 * D + h * H,))
        for i, (published, proof, forecast) in enumerate(
            [
                (-3, "receipt", 2.5),
                (-2, "current", 2.25),
                (0, "receipt", 1.5),
                (1, "recovered", 10.0),
                (2, "unverified", 60.0),
            ]
        ):
            fields = {"x": [[40 * D + h * H, forecast] for h in range(-1, 5)]}
            db.execute(
                "INSERT INTO issues VALUES(?,?,?,?,?,?,?)",
                (
                    i,
                    str(i),
                    40 * D + published * H,
                    40 * D - 4 * H,
                    proof,
                    "{}",
                    json.dumps(fields),
                ),
            )
    table = ts.score(db, None, "sample", now, [g])["stations"][0]["scores"]
    db.close()
    days = table["short"]["daily"]
    assert [d["n"] for d in days] == [4, 1]
    assert [d["partial"] for d in days] == [True, False]
    assert [d["bias"] for d in days] == [-31.25, 25]
    assert days[0]["rmse"] == pytest.approx(45.069, abs=0.001)
    assert days[0]["first_issue"] == 40 * D - 2 * H
    assert days[0]["last_issue"] == 40 * D
    assert days[0]["last_target"] == now
    assert sum(d["n"] for d in days) == table["short"]["n"]
    assert "daily" not in table["recovered"]
    assert table["next_day"] is None
    # The first publication is exactly six hours before the last reading.
    assert table["medium"]["n"] == 1
    assert table["medium"]["daily"][0]["first_target"] == now


def test_flow_history_checks_site_unit_and_age(tmp_path):
    (tmp_path / "store").mkdir()
    db = ts.archive(tmp_path, "sample")
    g = ts.Gauge("one", "Flow", "reach", "usgs", "independent", "flow")
    obs = sqlite3.connect(":memory:")
    obs.executescript("""
        CREATE TABLE series(id,site,source,parameter,unit,qualifier);
        CREATE TABLE obs(series_id,t,value);
        INSERT INTO series VALUES(1,'one','usgs','discharge','m3/s',NULL),
                                 (2,'two','usgs','discharge','m3/s',NULL),
                                 (3,'one','usgs','discharge','cfs',NULL);
        INSERT INTO obs VALUES(1,3600,4.25),(2,7200,100),(3,10800,100);
    """)
    vals = {"one": [[h * H, 3.0] for h in [1, 2, 3]]}
    db.execute(
        "INSERT INTO issues VALUES(1,'run',0,0,'receipt','{}',?)", (json.dumps(vals),)
    )
    scores = ts.score(db, obs, "sample", 5 * H, [g])["stations"][0]["scores"]
    assert scores["short"]["daily"][0]["bias"] == -1.25
    assert scores["short"]["n"] == 1
    assert (
        ts.score(db, obs, "sample", 32 * D, [g])["stations"][0]["scores"]["short"]
        is None
    )
    db.close()
    obs.close()


def test_backfill_scores_real_field_files_only_with_the_matching_live_token(tmp_path):
    """Write actual binary field files for two simulated post-publication outages."""
    import fdmr_py

    (tmp_path / "store/ledger").mkdir(parents=True)
    db = ts.archive(tmp_path, "sample")
    ledger = sqlite3.connect(tmp_path / "store/ledger/sample.sqlite")
    ledger.executescript("""
        CREATE TABLE cycles(cycle,kind,made);
        CREATE TABLE publication_receipts(cycle,kind,published);
    """)
    g = ts.Gauge("x", "One", "channel", "ioc", "boundary")
    base = tmp_path / "publish/sample"
    for day, token in [(1, "good"), (2, "wrong"), (3, "trial")]:
        cycle = base / f"1970010{day + 1}T0000Z"
        (cycle / "tidal").mkdir(parents=True)
        (cycle / "geometry").mkdir()
        start = day * D
        entry = {"id": "tidal", "now": start, "time": {"days": ["out"]}}
        index = {
            "region": "sample",
            "cycle": cycle.name,
            "now": start,
            "reaches": [entry],
            "publication_token": token,
        }
        if day == 3:
            index["trial"] = True
        (cycle / "index.json").write_text(json.dumps(index))
        (cycle / "geometry/tidal.json").write_text(
            json.dumps({"elements": [{"name": "channel"}]})
        )
        fdmr_py.write_field_file(
            str(cycle / "tidal/out.fdf"),
            "tidal",
            1,
            1,
            1,
            4,
            start,
            900,
            [("level", "m", False, [9.0, 2.0, 3.0, 4.0])],
        )
        made = json.dumps({"publication_token": "other" if day == 2 else token})
        ledger.execute("INSERT INTO cycles VALUES(?,'live',?)", (start, made))
        ledger.execute(
            "INSERT INTO publication_receipts VALUES(?,'live',?)", (start, start + 900)
        )
        for step in (1, 2, 3):
            db.execute("INSERT INTO radar VALUES('x',?,3.0)", (start + 900 * step,))
    ledger.commit()
    ledger.close()
    (base / "19700105T0000Z").mkdir()  # incomplete snapshot must not block the others
    assert ts.backfill(db, tmp_path, "sample", [g], 5 * D) == 1
    assert ts.backfill(db, tmp_path, "sample", [g], 5 * D) == 0
    score = ts.score(db, None, "sample", 5 * D, [g])["stations"][0]["scores"]["short"]
    assert score["n"] == 2
    assert score["daily"][0]["day"] == D
    assert score["daily"][0]["first_target"] == D + 1800
    assert score["daily"][0]["bias"] == 50
    assert score["daily"][0]["rmse"] == 70.711
    db.close()
