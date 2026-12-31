import json
import sqlite3
import numpy as np
from fdmr_runner import ledger
from fdmr_store import Store


def test_only_the_successfully_activated_build_receives_a_publication_time(tmp_path):
    path = tmp_path / "ledger.sqlite"
    db = ledger.connect(path)
    db.executemany("INSERT INTO cycles VALUES (?,?,?,?)", [
        (100, "live", 110, json.dumps({"publication_token": "failed-build"})),
        (100, "live:own", 111, json.dumps({"publication_token": "active-build"}))])
    db.commit()
    db.close()
    ledger.mark_published(path, {"now": 100, "publication_token": "active-build"}, 150)
    db = ledger.connect(path)
    assert db.execute("SELECT cycle,kind,published FROM publication_receipts").fetchall() == [(100, "live:own", 150)]
    db.close()
    ledger.mark_published(path, {"now": 100, "publication_token": "active-build"}, 160)
    db = ledger.connect(path)
    assert db.execute("SELECT published FROM publication_receipts").fetchone() == (150,)
    db.close()


def test_record_preserves_changed_observation_conversion(tmp_path, monkeypatch):
    db = ledger.connect(tmp_path / "ledger.sqlite")
    point = {"reach": "r", "source": "test", "site": "A", "parameter": "turbidity",
             "field": "ssc", "element": 0, "name": "A", "relation": '{"a":1,"b":1}'}
    monkeypatch.setattr(ledger, "check_points", lambda *args: [point])
    monkeypatch.setattr(ledger, "series", lambda *args: (0, 3600, np.full((1000, 1), 20.0)))
    for issue, a in ((100 * 3600, 1), (106 * 3600, 2)):
        point["relation"] = json.dumps({"a": a, "b": 1})
        index = {"now": issue, "time": {}, "reaches": [{"id": "r"}]}
        with_store = Store()
        try:
            assert ledger.record(db, tmp_path, tmp_path, index, with_store) > 0
        finally:
            with_store.close()
    rows = db.execute("SELECT DISTINCT x.cycle,p.relation FROM predictions x JOIN points p ON p.id=x.point ORDER BY x.cycle").fetchall()
    assert [json.loads(r)["a"] for _, r in rows] == [1, 2]
    # Force-keeping a counterpart cannot replace an already archived live issue.
    point["relation"] = '{"a":3,"b":1}'
    assert ledger.record(db, tmp_path, tmp_path, index, None, every_s=0) == 0
    db.close()


def test_migration_preserves_point_id_for_unchanged_legacy_conversion(tmp_path, monkeypatch):
    path = tmp_path / "old.sqlite"
    db = sqlite3.connect(path)
    db.executescript(ledger.SCHEMA.replace("field, element, relation)", "field, element)"))
    db.execute("INSERT INTO points VALUES (7,'r','test','A','turbidity','ssc',0,'A',?)", ('{"a": 1, "b": 1}',))
    db.commit()
    db.close()
    db = ledger.connect(path)
    point = {"reach": "r", "source": "test", "site": "A", "parameter": "turbidity",
             "field": "ssc", "element": 0, "name": "A", "relation": '{"a":1,"b":1}'}
    monkeypatch.setattr(ledger, "check_points", lambda *args: [point])
    monkeypatch.setattr(ledger, "series", lambda *args: (0, 3600, np.ones((1000, 1))))
    with_store = Store()
    try:
        ledger.record(db, tmp_path, tmp_path, {"now": 100 * 3600, "time": {}, "reaches": [{"id": "r"}]}, with_store)
    finally:
        with_store.close()
    assert db.execute("SELECT DISTINCT point FROM predictions").fetchall() == [(7,)]
    db.close()


def test_first_changed_version_is_retained_without_replacing_published_issue(tmp_path):
    db = ledger.connect(tmp_path / "versions.sqlite")
    previous = {"publication_token": "a", "model_version": {"code": "old", "region": "r", "calibration": "c"}}
    db.execute("INSERT INTO cycles VALUES (100,'live',101,?)", (json.dumps(previous),))
    db.execute("INSERT INTO publication_receipts VALUES (100,'live',102)")
    current = {**previous["model_version"], "code": "new"}
    assert ledger._keep_issue(db, 200, "live", "b", 3600, current)
    assert not ledger._keep_issue(db, 100, "live", "b", 3600, current)
    assert not ledger._keep_issue(db, 200, "live", "b", 3600, previous["model_version"])
    db.close()


def test_close_nominal_clocks_keep_both_issued_versions_once(tmp_path, monkeypatch):
    # A release followed by the scheduled cycle advanced only 01:15 -> 04:45.
    path = tmp_path / "delayed.sqlite"
    db = ledger.connect(path)
    monkeypatch.setattr(ledger, "check_points", lambda *args: [])
    previous = {"now": 4500, "publication_token": "release", "reaches": []}
    current = dict(previous, now=17100, publication_token="scheduled")
    try:
        for index in (previous, current):
            for kind in ("live", "live:ours"):
                ledger.record_issued(db, tmp_path, tmp_path, index, None, kind=kind)
            ledger.mark_published(path, index, index["now"] + 7200)
        for kind in ("live", "live:ours"):
            retry = dict(current, publication_token="late-retry")
            ledger.record_issued(db, tmp_path, tmp_path, retry, None, kind=kind)
            found = db.execute("SELECT made FROM cycles WHERE kind=? ORDER BY cycle", (kind,))
            assert [ledger._made(row[0])["publication_token"] for row in found] == ["release", "scheduled"]
            sampled = dict(retry, now=18000)
            ledger.record(db, tmp_path, tmp_path, sampled, None, kind=kind, every_s=ledger.EVERY_S)
        assert db.execute("SELECT count(*) FROM cycles").fetchone() == (4,)
        assert db.execute("SELECT count(*) FROM publication_receipts").fetchone() == (4,)
    finally:
        db.close()
