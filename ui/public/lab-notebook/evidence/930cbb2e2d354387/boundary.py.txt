"""Screen real stage support and reject an unjustified gauge transfer."""

from pathlib import Path
import csv, json, sys, re
from datetime import datetime, timedelta
from pyproj import Geod
from metadata import path, SMR
from rates import FT, HERE, OUT, digest


def inventory(folder):
    rows = {}
    source = {}
    for dataset in ("monitoring-locations", "time-series-metadata"):
        f = folder / (dataset + ".json")
        response = json.loads(f.read_bytes())
        assert not any(link.get("rel") == "next" for link in response["links"])
        records = [item["properties"] for item in response["features"]]
        assert len(records) == response["numberReturned"] < 3000
        assert len({r["id"] for r in records}) == len(records)
        source[dataset] = dict(
            sha256=digest(f), url=path(dataset), returned=len(records)
        )
        rows[dataset] = records
    stations = {r["id"]: r for r in rows["monitoring-locations"]}
    streams = [r for r in stations.values() if r["site_type_code"].startswith("ST")]
    series = rows["time-series-metadata"]
    sites = sorted({r["monitoring_location_id"] for r in series})
    assert all(v in stations for v in sites)
    all_starts = [r["begin"] for r in series if r.get("begin")]
    water = [
        dict(
            site=r["monitoring_location_id"],
            name=r["parameter_name"],
            code=r["parameter_code"],
            begin=r["begin_utc"],
        )
        for r in series
        if r["parameter_code"] in ("00065", "00060", "72137")
    ]
    station = folder / "smr.html"
    document = " ".join(
        re.sub("<[^<>]+>", " ", station.read_text(errors="replace")).split()
    )
    assert "SOUTH MOKELUMNE R AT W WALNUT GROVE RD" in document
    assert (
        "RIVER STAGE , FEET 1 ( event ) ( RIV STG ) DATA XCHG-FLOWWEST 12/20/2010"
        in document
    )
    return dict(
        cdec_smr=dict(
            sha256=digest(station), url=SMR, sensor=1, first_event="2010-12-20"
        ),
        metadata=source,
        streams=len(streams),
        beaver_slough_streams=sum(
            "BEAVER SLOUGH" in r["monitoring_location_name"] for r in streams
        ),
        available_sites=sites,
        stream_series=water,
        empty_dates=len(series) - len(all_starts),
        earliest_record=min(all_starts),
    )


def hours(event):
    prior = HERE.parent / "new_hope_events_20261230" / "stations.json"
    assert (
        digest(prior)
        == "bf7c36707490b9308fe2a93c8c562a5920f5077c8e03233e269bb94e6e8b148c"
    )
    st = json.loads(prior.read_bytes())
    for k in ("H.source", "cnrfc.source", "cdec.source"):
        assert digest(event / k) == st["sources"][k]["sha256"]
    assert st["offset_ft"] == -0.75
    elevations = {}
    seen = set()
    for record in csv.DictReader((event / "H.source").read_text().splitlines()):
        assert (
            record["STATION_ID"],
            record["UNITS"],
            record["DURATION"],
            record["SENSOR_NUMBER"],
        ) == ("BEN", "FEET", "H", "1")
        t = datetime.strptime(record["DATE TIME"], "%Y%m%d %H%M")
        assert t.minute == 0 and t not in seen
        seen.add(t)
        if record["DATE TIME"] != record["OBS DATE"] or record["DATA_FLAG"].strip():
            continue
        try:
            v = float(record["VALUE"])
        except ValueError:
            continue
        if -10 < v < 40:
            elevations[t] = (v + st["offset_ft"]) * FT
    assert len(elevations) == st["valid"]
    dist = Geod(ellps="WGS84").inv(*st["station"], *st["location"])[2]
    return elevations, dist


def compare(values, fore, aft):
    # Only a scale/coverage check. There is no temporal interpolation of a head.
    low = min(values)
    return dict(
        hours=len(values),
        ben_min_m=low,
        ben_max_m=max(values),
        difference_at_lowest_sample_m=[low - max(aft), low - min(aft)],
        strictly_lower_at_fixed_levels={
            stage: {
                str(offset): [sum(v < z + offset for v in values) for z in heights]
                for offset in (-0.30, 0.0, 0.30)
            }
            for stage, heights in (("initial", fore), ("final", aft))
        },
    )


def trial(event, folder):
    source = OUT / "results.json"
    assert (
        digest(source)
        == "626b455e92a22ec4f2c21d7bdc386df7744a285c494fd585f291f6b6792aa99a"
    )
    q = json.loads(source.read_bytes())
    levels = [
        (name, i, f["start_m"], f["finish_m"])
        for name, item in q["runs"].items()
        for i, f in enumerate(item["folds"])
    ]
    fore = [f[2] for f in levels]
    aft = [f[3] for f in levels]
    observations, dist = hours(event)
    checks = {}
    for i in (-1, 0, 1):
        t = datetime(1986, 3, 21) + timedelta(days=i)
        vals = [
            z for when, z in observations.items() if t <= when < t + timedelta(days=32)
        ]
        checks[str(i)] = dict(expected_hours=32 * 24, **compare(vals, fore, aft))
    for t in (datetime(1986, 3, 21), datetime(1986, 4, 22)):
        vals = [v for when, v in observations.items() if t.date() == when.date()]
        checks[t.date().isoformat()] = dict(
            expected_hours=24, **compare(vals, fore, aft)
        )
    return dict(
        usgs=inventory(folder),
        ben=dict(station_to_failure_m=dist, levels=levels, windows=checks),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    summary = trial(*map(Path, sys.argv[1:]))
    encoded = (
        json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
    dest = HERE / "stage.json"
    if dest.exists():
        assert encoded == dest.read_bytes()
    else:
        with dest.open("xb") as stream:
            stream.write(encoded)
    print(summary["usgs"])
    print(summary["ben"]["station_to_failure_m"])
    for name, w in summary["ben"]["windows"].items():
        print(name, w)
