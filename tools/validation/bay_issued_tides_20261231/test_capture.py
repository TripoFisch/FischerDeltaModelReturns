"""Small fabricated events only. No future readings are used to fit an offset."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import zlib

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast_evidence_20261231"))
from score import issued_bay_tides, tabulate  # noqa: E402


def fixture(folder):
    p = folder / "ledger"
    p.mkdir()
    with sqlite3.connect(p / "sf-bay-delta.sqlite") as c:
        c.executescript("""
            CREATE TABLE cycles(cycle,kind,recorded,made);
            CREATE TABLE publication_receipts(cycle,kind,published);
            INSERT INTO cycles VALUES(100,'live',120,'{"publication_token":"abc"}');
            INSERT INTO publication_receipts VALUES(100,'live',200);
        """)
    with sqlite3.connect(folder / "fdmr.sqlite") as d:
        d.executescript("""
            CREATE TABLE series(id,source,site,parameter,unit);
            CREATE TABLE obs(series_id,t,value);
            INSERT INTO series VALUES(1,'noaa-tides','A','water_level','m');
            INSERT INTO obs VALUES(1,3600,2.0),(1,7200,2.25),(1,10800,2.45),
                (1,14460,2.20),(1,18000,2.1),(1,21600,2.2);
        """)
    gauge = dict(id="A", name="Station", element=0, distance=81,
                 levels_m=[[3600 * h, v] for h, v in enumerate([0, 9, 9.2, 9.5, 8, 8, 8.1])])
    other = dict(gauge, id="B", distance=2500, element=None)
    raw = json.dumps(dict(model={}, release="test", sites=[gauge, other])).encode()
    a = folder / "issued-bay-tides.sqlite"
    with sqlite3.connect(a) as db:
        db.execute("CREATE TABLE issues(token, issue, published, captured, sha256, payload)")
        db.execute("INSERT INTO issues VALUES(?,?,?,?,?,?)",
                   ("abc", 100, 200, 3600, hashlib.sha256(raw).hexdigest(), zlib.compress(raw)))
    return a


def score(folder, end=18000):
    inventory, audit = set(), Counter()
    offers = list(issued_bay_tides(folder, 0, end, inventory, audit))
    return offers, audit, tabulate(inventory, offers, end)


def test_score_clock_distance_and_datum(tmp_path):
    assert score(tmp_path)[0] == []
    fixture(tmp_path)
    offers, audit, report = score(tmp_path)
    assert len(offers) == 1 and report["coverage"] == dict(configured=2, forecast=1, matched=1, mature=0)
    point, offer = offers[0]
    sample, = offer.samples
    assert point.id == "A" and sample.t == 10800 and sample.day == 1
    assert sample.error == pytest.approx(10) and sample.observed == pytest.approx(20)
    assert audit == {"outsideBayGrid": 1, "missingTideEndpoint": 2}
    assert len(score(tmp_path, 21600)[0][0][1].samples) == 2


def test_reject_stale_receipt_and_bad_digest(tmp_path):
    a = fixture(tmp_path)
    with sqlite3.connect(a) as db:
        db.execute("UPDATE issues SET token='other'")
    assert score(tmp_path)[1]["unverifiedTideIssue"] == 1
    with sqlite3.connect(a) as db:
        db.execute("UPDATE issues SET token='abc',sha256='bad'")
    with pytest.raises(ValueError, match="checksum"):
        score(tmp_path)


def test_keep_first_eligible_release_even_if_unobserved(tmp_path):
    a = fixture(tmp_path)
    with sqlite3.connect(a) as db:
        db.execute("INSERT INTO issues SELECT 'two',101,201,201,sha256,payload FROM issues")
    with sqlite3.connect(tmp_path / "ledger/sf-bay-delta.sqlite") as db:
        db.executescript("""
            INSERT INTO cycles VALUES(101,'live',180,'{"publication_token":"two"}');
            INSERT INTO publication_receipts VALUES(101,'live',201);
        """)
    offers, _, report = score(tmp_path, 7200)
    assert len(offers) == 1 and not offers[0][1].samples and not report["measures"]


def test_offshore_change_kept_separate(tmp_path):
    path = fixture(tmp_path)
    with sqlite3.connect(path) as db:
        raw, = db.execute("SELECT payload FROM issues").fetchone()
        data = json.loads(zlib.decompress(raw))
        data["sites"][0].update(reach="coast", excluded_bay_m=2929, distance=866.6)
        revised = json.dumps(data).encode()
        db.execute("UPDATE issues SET sha256=?,payload=?",
                   (hashlib.sha256(revised).hexdigest(), zlib.compress(revised)))
    offers, _, report = score(tmp_path)
    assert offers[0][0].reach == "coast" and report["measures"][0]["role"] == "coast_tide"
    assert report["measures"][0]["total"]["sites"][0]["area"] == "Pacific coast"
