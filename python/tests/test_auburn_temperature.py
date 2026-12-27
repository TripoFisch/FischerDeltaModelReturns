"""Check station identity, timing, coverage and aggregation without contacting the services."""
from pathlib import Path
import sqlite3

import pytest

HERE = Path(__file__).resolve().parents[2]/"tools/validation/auburn_temperature_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import other_gauges
    import regional
    import station_counts
    import tukwila_clock

    return other_gauges, regional, station_counts, tukwila_clock


def test_auburn_is_not_tukwila(study):
    source, _, _, _ = study
    auburn = source.read(HERE/"sources.json")
    assert not auburn["supported"] and not auburn["available"]["series.json"]
    assert not any(r["parameter_code"] == "00010" for r in auburn["available"]["all.json"])
    alternate = source.read(HERE/"alternate.json")
    chosen, = [s for s in alternate["candidates"] if s["eligible"]]
    assert chosen["site"] != auburn["site"] and chosen["channel"] == "duwamish-upper-fischer"
    assert all(m["present"] >= .8*m["expected"] for m in alternate["windows"].values())


def test_source_versions_block_two_week_study(study):
    _, _, _, clock = study
    archive = clock.read(HERE/"temperatures.json")
    assert len(archive["observations"]) == 99496
    observed = clock.read(HERE/"clocks.json")
    points = observed.pop("sscofs")
    assert all(p["nearest_m"] > 500 for p in points.values())
    assert clock.match(archive) == observed
    assert not observed["qualified"] and not observed["shared"]["eligible"]
    assert observed["quarters"] == [0, 0, 3, 6]
    assert sum(min(row["targets"]) >= 20 for row in observed["starts"]) == 31
    assert observed["years"]["2025"]["available"] == 0
    archive["site"] = "12113000"
    with pytest.raises(AssertionError):
        clock.match(archive)


def test_measurement_cutoff_and_flags(study):
    _, _, snap, _ = study
    assert snap.qualified("rws", "Ongecontroleerd:00")
    assert not snap.qualified("rws", "Ongecontroleerd:51")
    assert not snap.qualified("cdec", "x")
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE series(id,unit,source,site,parameter)")
        db.execute("INSERT INTO series VALUES(1,'degC','usgs','x','water_temperature')")
        db.execute("CREATE TABLE obs(series_id,t,value,qualifier)")
        db.executemany("INSERT INTO obs VALUES(1,?,12,'Provisional')",
                       [(t,) for t in [snap.START-3600, snap.START, snap.START+1, snap.END-3600, snap.END]])
        result = snap.capture(db, "usgs", "x")
        assert result["present"] == result["usable"] == 2
        assert result["missing_or_excluded"] == list(range(1, 599))


def test_requests_are_not_release_inputs(study):
    _, reg, _, _ = study
    raw = reg.read(HERE/"regional.json")
    records = reg.inventory(reg.read(HERE/"counts.json"), raw["usgs"])
    assert records == raw["regions"]
    assert sum(r["passed"] for r in records.values()) == 31
    assert sum(len(r["requested"]) for r in records.values()) == 32
    assert sum(len(r["releases"]) for r in records.values()) == 7
    assert not records["puget-sound"]["requested"]["12113000"]["passes"]
    portland = records["columbia"]["requested"]["14211720"]
    assert (portland["agency"], portland["stored"], portland["shared_hours"]) == (599, 567, 566)
    assert not records["columbia"]["temperature"]
    freeport = raw["usgs"]["11447650"]
    assert freeport["instruments"][freeport["selected"]]["label"] is None
    assert freeport["present"] == 600
