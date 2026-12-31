"""Offline RYF identity and support checks. Never fetch readings or apply an offset."""

import csv
from datetime import datetime, timedelta
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HISTORIC = "USGS-11455385"
DAYS = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
SENSORS = {"1": "FEET", "20": "CFS", "21": "FT/SEC"}
PAGES = {
    "station": "378ad283d910db9af16c53033a74615127a9ca571d10a4f50a509b4f22db5c7d",
    "location": "933cb2a62b46436a08ea3ab00655d7d57279f221707ca68bc4895457b464f965",
    "timeseries": "521884065ae041b1ff8a1fc7072838e2e88ae64b129fa1a0f18af143be6f5d03",
}
INPUTS = {
    "ryer_stage_reference_20261231/plan.md":
        "393f8fbd3ff4eee960514ae32c07469a8985be670fd922fc28208c746945a516",
    "fork_downstream_20261231/signs.json":
        "98e5d7ee6f9a5e26c7eb84021565469f543e5c8e197fd51baefa576918504ed9",
    "fork_downstream_20261231/receipt.json":
        "23164cb7ae8d63efc6981413f757e1da76a086e0677e5103c1b7a4fb2381ce8f",
    "prospect_transfer_20261231/sources.json":
        "f7b08a8b28ea0b9133b1bb7285c7630124568545de78e776d5a3753a3bafc710",
    "ryer_meter_20261231/sources.json":
        "d06b66e0b5b8a3764749d7387fa026019fd7dbe98efd1e430452ded184cce50d",
    "cross_channel_risk_20261231/events.csv":
        "3f89687bd4367dee09f68010b17a8a1bc1eae57ffc491babf148d60e71e07ad2",
    "fork_stage_offsets_20261231/coverage.csv":
        "85b38fdf7850fceed0484166e924b46583a74cdbd294f8fe1987203706f38fe9",
    "freeport_transition_20261231/starts.csv":
        "45fe6d6fd06322d0e3946ead005ca6182b5066ce903e31357ce6944696403fec",
}


def snapshot(station, location, timeseries):
    """Reduce saved metadata only. Hold on revised source bytes, including API clocks."""
    docs = [p.read_bytes() for p in (station,location,timeseries)]
    for name,data in zip(PAGES,docs,strict=True):
        assert sha256(data).hexdigest() == PAGES[name], name
    html = unescape(re.sub(r"<[^>]*>", " ", docs[0].decode()))
    page = " ".join(html.split())
    assert "CACHE SLOUGH ABOVE RYER ISLAND FERRY" in page
    assert "Station ID RYF Elevation 2 ft" in page
    assert "Operator US Bureau of Reclamation Maintenance US Bureau of Reclamation" in page
    for number,label in (("1","RIV STG"),("20","FLOW"),("21","VLOCITY")):
        assert f"{SENSORS[number]} {number} ( event ) ( {label} ) DATA XCHG-FLOWWEST" in page
    assert "flow and water quality transitioned to USBR on 12/1/2025" in page
    assert not re.search(r"\b(?:NAVD|NGVD|datum)",page,re.I)
    loc = json.loads(docs[1])["properties"]
    assert loc["id"] == HISTORIC
    site = {k:loc[k] for k in ("id","altitude","altitude_accuracy","vertical_datum",
                               "altitude_method_name","time_zone_abbreviation","uses_daylight_savings")}
    listings = json.loads(docs[2])
    series = [r["properties"] for r in listings["features"]]
    assert len(series) == listings["numberReturned"] == 16
    assert not any(link["rel"] == "next" for link in listings["links"])
    assert all(p["monitoring_location_id"] == HISTORIC for p in series)
    (water,) = [s for s in series if s["parameter_code"] in ("00065","63160")]
    return dict(source_sha256=PAGES, agency="USBR", exchange="FLOWWEST", station="RYF",
                duration="E", flow_and_quality_transfer="2025-12-01", sensors=SENSORS,
                site=site, survey_tie_supplied=False, metadata_timestamp=listings["timeStamp"],
                metadata_count=len(series), parameters=sorted({p["parameter_code"] for p in series}),
                legacy_level={k:water[k] for k in ("id","parameter_code","parameter_name","unit_of_measure",
                              "computation_identifier","begin_utc","end_utc","monitoring_location_id")})


def data(key):
    raw = (ROOT/key).read_bytes().replace(b"\r\n",b"\n")
    assert sha256(raw).hexdigest() == INPUTS[key], key
    if key.endswith(".csv"):
        return list(csv.DictReader(raw.decode().splitlines()))
    if key.endswith(".json"):
        return json.loads(raw)


def support(metadata):
    data("ryer_stage_reference_20261231/plan.md")
    assert metadata["station"] == "RYF" and metadata["agency"] == "USBR"
    assert metadata["source_sha256"] == PAGES and metadata["exchange"] == "FLOWWEST"
    assert metadata["duration"] == "E" and metadata["sensors"] == SENSORS
    assert metadata["survey_tie_supplied"] is False
    station = metadata["site"]
    assert station["id"] == HISTORIC and station["vertical_datum"] == "NAVD88"
    assert station["altitude_method_name"] == "Interpolated from Digital Elevation Model"
    assert (station["altitude"],station["altitude_accuracy"]) == (2.,4.3)
    old = metadata["legacy_level"]
    assert old["parameter_code"] == "00065" and old["monitoring_location_id"] == HISTORIC
    assert old["unit_of_measure"] == "ft" and "63160" not in metadata["parameters"]
    assert old["end_utc"] == "2025-10-01T06:45:00+00:00"
    assert metadata["flow_and_quality_transfer"] == "2025-12-01"
    catalog = data("fork_downstream_20261231/signs.json")["pages"]
    transfer = data("prospect_transfer_20261231/sources.json")
    spatial = data("fork_downstream_20261231/receipt.json")["stations"]["RYF"]
    audit = data("ryer_meter_20261231/sources.json")
    assert audit["section"]["usgs_sha256"] == PAGES["location"]
    assert spatial["metadata_sha"] == transfer["stations"]["RYF"]["sha256"] == PAGES["station"]
    assert catalog["RYF.html"]["sha256"] == audit["section"]["cdec"] == PAGES["station"]
    reach = spatial["options"][0]
    assert (reach["code"],reach["upstream"],reach["downstream"]) == (398,316,350)
    assert reach["fraction"] == audit["section"]["sources"]["cdec"]["fraction"]
    clock = data("cross_channel_risk_20261231/events.csv")
    assert tuple(r["day"] for r in clock) == DAYS
    starts = [r for r in data("freeport_transition_20261231/starts.csv") if
              r["station"] == "RYF" and r["field"] == "stage" and r["method"] in ("base","dsm")]
    levels = {(r["start"],r["period"],r["method"]):r for r in starts}
    assert len(starts) == len(levels) == 36
    previous = [r for r in data("fork_stage_offsets_20261231/coverage.csv") if
                r["site"] == "RYF" and r["method"] in ("base","dsm")]
    assert len(previous) == 2 and {r["method"] for r in previous} == {"base","dsm"}
    pages = [r for r in [*catalog.values(),*transfer["pages"].values()]
             if "JSONDataServlet" in r["url"] and "RYF" in r["url"]]
    assert len(pages) == len(clock)
    for row in clock:
        d = row["day"]
        item = audit["checks"][d]
        begin, end = datetime.fromisoformat(row["issued"]), datetime.fromisoformat(row["ends"])
        assert datetime.fromisoformat(old["end_utc"]) < begin
        assert metadata["flow_and_quality_transfer"] < begin.date().isoformat()
        capacity = (end-begin) // timedelta(minutes=15)
        assert capacity == (1328 if d == "11-19" else 1344)
        (match,) = [page for page in pages if page["sha256"] == item["page"]]
        source = urlsplit(match["url"])
        assert source.scheme == "https" and source.hostname == "cdec.water.ca.gov"
        assert source.path == "/dynamicapp/req/JSONDataServlet"
        q = parse_qs(source.query)
        assert q["Stations"] == ["MIR,RYF,SGG"] and q["SensorNums"] == ["1,20,21"]
        assert q["dur_code"] == [metadata["duration"]]
        assert q["Start"] == [begin.date().isoformat()] and q["End"] == [end.date().isoformat()]
        assert item["stage_projection_fraction"] == reach["fraction"]
        assert not item["flags"]
        n = item["valid"]
        for sensor in SENSORS:
            assert item["stamps"][sensor] == n
            assert item["absent"][sensor] == capacity-n
        assert n == item["week1"] + item["week2"]
        for record in previous:
            method = record["method"]
            assert record[d+"_ok"] == "True" and int(record[d+"_n"]) == n
            for period,count in (("all",n), ("week1",item["week1"]), ("week2",item["week2"])):
                original = levels[d,period,method]
                assert original["supported"] == "True" and int(original["n"]) == count
        yield dict(launch_utc=row["issued"], through_utc=row["ends"], site="RYF",
                   sensor=1, duration="E", units="FEET", possible=capacity,
                   paired=n, week1=item["week1"], week2=item["week2"], missing=capacity-n,
                   event_sha256=item["page"], verified_vertical_tie=False)


def render(directory, metadata):
    rows = list(support(metadata))
    assert sum(r["paired"] for r in rows) == 8032
    assert sum(r["missing"] for r in rows) == 16
    directory.mkdir(exist_ok=False)
    with (directory/"support.csv").open("x",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    receipt = dict(inputs=INPUTS, metadata_sha256=sha256(
        json.dumps(metadata,sort_keys=True).encode()).hexdigest(),
        covered_starts=len(rows), independently_verified_corrections=0,
        absolute_elevation_rescored=False, operational_change=False)
    (directory/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")


def verify():
    from tempfile import TemporaryDirectory

    source = json.loads((HERE/"metadata.json").read_bytes())
    with TemporaryDirectory() as tmp:
        replay = Path(tmp)/"audit"
        render(replay,source)
        for name in ("support.csv","audit.json"):
            assert (replay/name).read_bytes() == (HERE/name).read_bytes().replace(b"\r\n",b"\n")
    for unexpected in (dict(station="RYI"), dict(duration="H"), dict(agency="USGS"),
                       dict(survey_tie_supplied=True), dict(sensors={"1":"m"})):
        try:
            list(support({**source,**unexpected}))
        except AssertionError:
            continue
        raise AssertionError(unexpected)
    print("Six RYF sources paired. No vertical transformation authorized.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions enabled")
    if len(sys.argv) == 1:
        verify()
    elif len(sys.argv) == 5:
        out, *pages = map(Path,sys.argv[1:])
        metadata = snapshot(*pages)
        render(out,metadata)
        (out/"metadata.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    else:
        raise SystemExit("Expected no arguments or NEW_DIRECTORY RYF_HTML USGS_LOCATION USGS_METADATA")
