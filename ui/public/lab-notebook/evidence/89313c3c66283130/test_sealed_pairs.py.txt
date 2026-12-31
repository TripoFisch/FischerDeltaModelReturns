"""Tests for the two independently frozen forecasts. Requires no live store."""
import importlib.util
from pathlib import Path
import sqlite3

import pytest

spec = importlib.util.spec_from_file_location("sealed_pairs", Path(__file__).with_name("sealed_pairs.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def test_clock_ties_uniqueness_and_gaps():
    points = [(t, {"issued": float(t)}) for t in (3600, 7200, 10800, 14400)]
    observed = {1800: (0., False), 5400: (42., True), 9000: (9., False)}
    assert list(v.match(points, observed, 1800, 10000)) == [
        (3600, 1800, False, {"issued": 3600.}),
        (7200, 5400, True, {"issued": 7158.})]
    assert list(v.match(points, {5400: (3., False)}, 1800, 14400)) == [
        (3600, 5400, False, {"issued": 3597.})]
    assert not list(v.match(points, observed, 0, 14400))


def test_receipts_quality_and_real_signs():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
        CREATE TABLE series(id,source,site,parameter,unit);
        INSERT INTO series VALUES(1,'usgs','test','discharge','m3/s');
        CREATE TABLE obs(series_id,t,value,qualifier,fetched_at);
        INSERT INTO obs VALUES(1,1000,66,'Approved',1200),
            (1,1001,-8,'Provisional',1200),(1,1002,12,'Approved',1201),
            (1,1003,70,'Ice',1200),(1,1004,-5,'Approved',1003);
        """)
        station = ("inland", "discharge", "usgs", "test", 1)
        audit = v.Counter()
        assert v.readings(db, station, 1000, 1200, audit) == {1001: (-8., True)}
        assert audit == {"unverifiedReceipt": 2, "unknownQuality": 1}
        db.execute("UPDATE series SET unit='ft3/s'")
        with pytest.raises(ValueError):
            v.readings(db, station, 1000, 1200, audit)
    finally:
        db.close()


def test_site_gate_and_equal_station_weight():
    pairs = [(t, t, True, {"issued": 3., "blend": 2.}) for t in range(3600, 43201, 3600)]
    track = [(p[0], {}) for p in pairs]
    sample = v.assess(track, pairs, 0, 86400, 12, 86400)
    assert sample["supported"] and sample["withoutProvisional"] is None
    assert not v.assess(track, pairs, 0, 86400, 12, 86399)["supported"]
    assert not v.assess(track, pairs[:-1], 0, 86400, 12, 86400)["supported"]
    assert not v.assess(track, pairs, 0, 172800, 18, 172800)["supported"]
    other = dict(supported=True, rms=dict(issued=4., blend=5.))
    report = v.aggregate([{"d": sample}, {"d": other}], "d")
    assert report["equalStationRms"]["issued"] == pytest.approx((25/2)**.5)
    assert report["againstIssued"]["blend"] == dict(better=1, worse=1, tied=0, worseOver5=1)


def test_separate_delta_competitor_only():
    t = 91000
    times = [(t,1,False,dict(issued=1., DSM2=2.))]
    assert v.metrics(times)["DSM2"] == 2.
    assert "DSM2" not in v.metrics([(t,1,False,dict(issued=3.))])
