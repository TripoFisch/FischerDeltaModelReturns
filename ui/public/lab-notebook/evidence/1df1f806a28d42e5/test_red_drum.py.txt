"""Protect the trawl denominator and avoid assigning thermometers across waterways."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/red_drum_20261227"


@pytest.fixture
def delta(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import river_coverage
    import lake_borgne

    return river_coverage, lake_borgne


def test_same_river_and_mask_required(delta):
    water, _ = delta
    data = water.read(HERE / "sites.json")
    gauge = water.read(HERE / "coverage.json")
    for site, point in data["points"].items():
        name = gauge["names"].get(site, "")
        assert water.selected(point, site, name) == (site in gauge["eligible"])
        assert not water.selected(point | dict(eligible=False), site, name)
    assert data["points"][water.REJECT]["eligible"]
    assert water.REJECT not in gauge["eligible"]
    assert gauge["temperature_only"] == "07381600"
    for record in gauge["eligible"].values():
        assert record["thermal"] == water.adequate(record["00010"])
        assert record["paired_salinity_hours"] == 0 and "90860" not in record


def test_both_seasons_and_recent_month(delta):
    water, _ = delta
    data = {m: {"adequate": True} for m in water.MONTHS}
    data["2024-07"]["adequate"] = False
    assert water.adequate(data)
    data["2025-07"]["adequate"] = False
    assert not water.adequate(data)
    data["2025-07"]["adequate"] = True
    data["2026-12"]["adequate"] = False
    assert not water.adequate(data)


def test_red_drum_tow_duplicate_and_unknown_records(delta):
    _, survey = delta
    sites = {"64": dict(xy=[-89., 30.])}
    row = dict(time="1998-11-20T12:00:00Z", SampleCode="1", StationCode="64", latitude="30", longitude="-89",
               Tow_Time="10", GearCode="101", SubBay="Lake Borgne", SpeciesCode="2060", TotalNumber="2",
               GearObservationCode="0", scientificName=survey.NAME, commonName="RED DRUM", cpue="1.2")
    assert survey.reduce_tow([row, row], sites)["number"] == 2
    conflict = row | dict(TotalNumber="1")
    assert survey.reduce_tow([row, conflict], sites)["reason"] == "conflicting species totals"
    flagged = row | dict(GearObservationCode="1")
    assert survey.reduce_tow([flagged], sites)["reason"] == "gear note"
    other = row | dict(SpeciesCode="11", scientificName="OTHER", commonName="OTHER")
    assert survey.reduce_tow([other], sites)["reason"] == "no explicit drum row"
    zero = row | dict(TotalNumber="0", cpue="0.0")
    assert survey.reduce_tow([zero, other], sites)["number"] == 0


def test_dated_tows_and_station_counts(delta):
    _, survey = delta
    data = survey.read(HERE / "tows.json")
    assert all(not p["eligible"] for p in data["geography"].values())
    report = survey.summarize(data["tows"])
    assert report == survey.read(HERE / "support.json")
    assert len(data["tows"]) == 1697
    assert [r["total"]["detections"] for r in report.values()] == [6, 3]
    for g in report.values():
        assert not g["qualified"]
        for metric in ("tows", "detections", "individuals"):
            assert sum(r[metric] for r in g["by_station"].values()) == g["total"][metric]
