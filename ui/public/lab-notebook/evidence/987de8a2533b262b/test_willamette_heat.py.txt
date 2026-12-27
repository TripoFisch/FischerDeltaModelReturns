"""Portland water-temperature coverage, independent of forecast quality."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/willamette_heat_20261227"


@pytest.fixture
def port(monkeypatch):
    for folder in ("columbia_thermal_20261227", "morgan_heat_20261227", HERE.name):
        monkeypatch.syspath_prepend(str(HERE.parent/folder))
    import portland
    return portland


def test_nearby_temperature_requires_depth_support(port):
    site = port.read(HERE/"site.json")
    assert site["site"] == "14211720" and site["category"] == "ST-TS"
    assert site["station"]["reach"] == "willamette-milwaukie-multnomah"
    assert site["station"]["offset_m"] < 250
    assert site["nwps"]["primaryName"] == "Stage" and site["nwps"]["secondaryName"] == "Flow"
    assert len(site["sscofs"]) == 2
    for point in site["sscofs"].values():
        assert point["nearest_m"] < 500 and not point["immersion_verified"]
        assert point["code"] == "wrap"


def test_sensor_time_is_separate_from_receipt_and_revision(port):
    doc = port.read(HERE/"timing.json")
    assert len(doc["hours"]) == 567
    assert all(port.START <= t < port.END and t <= fetched <= doc["captured"]
               for t, fetched, status, present in doc["hours"])
    study = port.read(HERE/"mismatch.json")
    assert study["agency"] == 599 and study["common"] == 566
    assert len(study["missing"]) == study["modified_after"] == 33
    assert len(study["local_only"]) == 1
    assert all(port.instant(row["next_retrieved"]) < port.instant(row["modified"]) for row in study["missing"])


def test_cutoff_cannot_include_a_revision_or_late_reading(port):
    import morgan_water

    h = port.H
    start = port.instant("2026-04-01T00:00Z")
    records = {start-i*h: (20., start) for i in range(1, 75)}
    assert morgan_water.prior(records, start, 2)["latest"] == start-2*h
    assert morgan_water.prior(records, start, 6)["latest"] == start-6*h
    for i in (2, 3, 4):
        records[start-i*h] = (21., start+1)
    changed = morgan_water.prior(records, start, 2)
    assert not changed["ok"] and changed["revised"] == 3 and changed["latest"] == start-5*h
    assert morgan_water.prior(records, start, 6)["ok"]


def test_sample_rejects_wrong_sensor_duplicate_and_quality(tmp_path, port):
    xy = port.verified_series()["xy"]
    csv = tmp_path/"sample.csv"
    url = ("https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?"
           "monitoring_location_id=USGS-14211720&parameter_code=00010&limit=10000&"
           "time=2026-12-01T00:00Z/2026-12-01T02:59:59Z")
    fields = ("time_series_id,monitoring_location_id,parameter_code,statistic_id,unit_of_measure,"
              "x,y,time,qualifier,approval_status,value,last_modified\n")
    meta = port.verified_series()
    prefix = f"{meta['series']},USGS-14211720,00010,00011,degC,{xy[0]},{xy[1]},2026-12-01T"
    stamp = "2026-12-01T04:00:00.001Z"
    good = prefix+"00:00Z,,Approved,12,"+stamp+"\n"
    bad = prefix+"01:00Z,Ice,Provisional,13,"+stamp+"\n"
    half = prefix+"02:30Z,,Approved,14,"+stamp+"\n"
    csv.write_text(fields+good+bad+half, encoding="utf8")
    start, _, flags, kept = port.sample(csv, url, meta)
    assert flags == {"Approved": 1, "flagged": 1, "off_hour": 1}
    assert kept == [[start, 12., start+4*port.H+1]]
    with pytest.raises(AssertionError):
        port.sample(csv, url, meta | {"series": "different"})
    csv.write_text(fields+good+good, encoding="utf8")
    with pytest.raises(AssertionError):
        port.sample(csv, url, meta)


def test_usable_versions_and_shared_weather_support(port):
    archive = port.read(HERE/"temperatures.json")
    assert len(archive["receipts"]) == 48
    assert archive["checked_overlap"] == {"records": 1199, "exact_hours": 599}
    assert len(archive["observations"]) == sum(archive["status"].get(k, 0) for k in ("Approved", "Provisional"))
    assert all(t % port.H == 0 and -2 <= v <= 40 and t < port.END for t, v, _ in archive["observations"])
    clocks = port.read(HERE/"clocks.json")
    assert port.match(archive) == clocks
    assert len(clocks["starts"]) == 35
    assert sum(row["weather"] for row in clocks["starts"]) == 25
    changes = {t: m for t, v, m in archive["observations"]}
    for item in clocks["starts"]:
        issue = item["issue"]
        good = min(item["targets"]) >= 20
        both_changes = True
        for lag in (2, 6):
            last = issue-lag*port.H
            times = [t for t in range(last-71*port.H, last+1, port.H) if changes.get(t, issue+1) <= issue]
            history = item["prior"][str(lag)]
            assert len(times) == history["available"]
            assert max(times, default=None) == history["latest"]
            good &= len(times) >= 58 and max(times) >= last-2*port.H
            both_changes &= bool(times) and changes.get(max(times)-port.DAY, issue+1) <= issue
        assert item["ok"] == good
        assert item["shared"] == (good and both_changes and item["weather"])
    assert sum(clocks["shared"]["quarters"]) == sum(int(x["shared"]) for x in clocks["starts"])
    with pytest.raises(AssertionError):
        port.match(archive | {"site": "14211550"})
