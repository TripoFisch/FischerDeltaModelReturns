import json
import sqlite3
import zlib
from contextlib import closing

import pytest
from issue_editions import editions


def archive():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE cycles(cycle,kind,recorded,made);
        CREATE TABLE publication_receipts(cycle,kind,published);
    """)
    return db


def add(db, cycle, release, kind="live:ours", version="ours", when=200):
    raw = json.dumps(
        {
            "version": version,
            "release": release,
            "extra": "never publish other metadata",
        }
    )
    db.execute(
        "INSERT INTO cycles VALUES (?,?,?,?)",
        (cycle, kind, cycle + 1, zlib.compress(raw.encode()).hex()),
    )
    db.execute("INSERT INTO publication_receipts VALUES (?,?,?)", (cycle, kind, when))


START = "1970-01-01T00:03:20Z"


def test_exact_public_time_and_variant_only():
    with closing(archive()) as db:
        add(db, 100, "1.2.0")
        add(db, 100, "1.8.2", "live", "dsm2")
        add(db, 101, "2.0.1", when=201)
        assert editions(db, [START, START]) == {START: "1.2.0"}
        assert editions(db, []) == {}
        assert editions(db, ["1970-01-01T00:03:19Z"]) == {}


@pytest.mark.parametrize(
    "release", [None, 123, "1.2.0 extra", "1.2", "v1.0.3", "2.2.2\n", "٣.٢.١"]
)
def test_unproved_versions_are_absent(release):
    with closing(archive()) as db:
        add(db, 100, release)
        assert editions(db, [START]) == {}


def test_collisions_and_mislabeled_runs_are_absent():
    with closing(archive()) as db:
        add(db, 101, "1.2.0", version="dsm2")
        assert editions(db, [START]) == {}
        add(db, 102, "1.2.0")
        add(db, 103, "1.2.0")
        assert editions(db, [START]) == {}
    with closing(archive()) as db:
        add(db, 201, "1.2.0")
        assert editions(db, [START]) == {}
