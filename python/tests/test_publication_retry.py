"""Ledger behavior when a publish build is recorded before its link is activated."""

import sqlite3

import numpy as np
import pytest

from fdmr_runner import ledger
from fdmr_store import Store


@pytest.fixture
def recorder(tmp_path, monkeypatch):
    path = tmp_path / "ledger.sqlite"
    db = ledger.connect(path)
    store = Store()
    point = {"reach": "r", "source": "g", "site": "S", "parameter": "discharge",
             "field": "flow", "element": 0, "name": "test gauge"}
    monkeypatch.setattr(ledger, "check_points", lambda *args: [point])

    def series(cdir, reach, axis, field, columns, now):
        steps = axis["steps"]
        value = axis["value"] if field == "flow" else axis["value"] - 1
        return now, 3600, np.full((steps, 1), value)

    monkeypatch.setattr(ledger, "series", series)

    def build(issue, token, value, steps=2, kind="live"):
        index = {"now": issue, "time": {"value": value, "steps": steps},
                 "reaches": [{"id": "r", "source_fields": {"flow": "flow_source"}}]}
        if token:
            index["publication_token"] = token
        return ledger.record(db, tmp_path, tmp_path, index, store, kind=kind), index

    yield db, path, build
    db.close()
    store.close()


@pytest.mark.parametrize("kind", ["live", "live:variant"])
def test_same_issue_retry_preserves_failed_build_and_certifies_activated_predictions(recorder, kind):
    db, path, build = recorder
    count, first = build(100, "attempt-a", 17, kind=kind)
    assert count == 2
    count, success = build(100, "attempt-b", 24, steps=1, kind=kind)
    assert count == 1
    assert build(100, "attempt-b", 99, kind=kind)[0] == 0  # repeat of the pending build
    assert build(100, "attempt-a", 17, kind=kind)[0] == 0  # stale invocation after replacement
    ledger.mark_published(path, first, 130)
    assert db.execute("SELECT * FROM publication_receipts").fetchall() == []
    ledger.mark_published(path, success, 145)
    assert build(100, "attempt-c", 60, kind=kind)[0] == 0
    assert db.execute("SELECT cycle,kind,published FROM publication_receipts").fetchall() == [(100, kind, 145)]
    assert db.execute("SELECT t,value,source FROM predictions").fetchall() == [(100, 24, 23)]
    failed = db.execute("SELECT token,recorded,made FROM failed_cycles WHERE cycle=100 AND kind=?", (kind,)).fetchone()
    assert failed[0] == "attempt-a" and failed[1] > 0
    assert ledger._made(failed[2])["time"]["value"] == 17
    assert db.execute("SELECT t,value,source FROM failed_predictions WHERE token='attempt-a' ORDER BY t").fetchall() == [
        (100, 17, 16), (3700, 17, 16)]
    assert db.execute("SELECT token,point FROM failed_baseline_snapshots").fetchall() == [("attempt-a", 1)]
    assert db.execute("SELECT COUNT(*) FROM baseline_snapshots").fetchone() == (1,)


def test_unactivated_build_does_not_consume_the_live_sampling_interval(recorder):
    db, path, build = recorder
    assert build(100, "failed", 10)[0] == 2
    count, later = build(3700, "activated", 20)
    assert count == 2
    ledger.mark_published(path, later, 3710)
    assert build(3800, "too-soon", 30)[0] == 0
    assert db.execute("SELECT cycle FROM cycles ORDER BY cycle").fetchall() == [(100,), (3700,)]


def test_a_legacy_issue_remains_immutable_and_counts_for_sampling(recorder):
    db, _, build = recorder
    assert build(100, None, 17)[0] == 2
    assert build(100, "new-build", 20)[0] == 0
    assert build(3700, "too-soon", 30)[0] == 0
    assert db.execute("SELECT DISTINCT value FROM predictions").fetchall() == [(17,)]


def test_retry_that_fails_during_recording_rolls_back_archival(recorder):
    db, _, build = recorder
    assert build(100, "original", 17)[0] == 2
    db.execute("""CREATE TRIGGER reject_value BEFORE INSERT ON predictions WHEN new.value=24
               BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="test failure"):
        build(100, "retry", 24)
    assert not db.in_transaction
    assert db.execute("SELECT DISTINCT value FROM predictions").fetchall() == [(17,)]
    assert db.execute("SELECT COUNT(*) FROM failed_cycles").fetchone() == (0,)
    assert db.execute("SELECT COUNT(*) FROM failed_baseline_snapshots").fetchone() == (0,)
    assert db.execute("SELECT COUNT(*) FROM baseline_snapshots").fetchone() == (1,)
