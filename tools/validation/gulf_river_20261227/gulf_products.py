"""Keep Louisiana rating stations, stage guidance and river model reaches distinct."""

from math import asin, cos, isfinite, radians, sin, sqrt
from pathlib import Path
from statistics import fmean
import sys
import tomllib
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import H, checked, instant, read, save

NWPS = "https://api.water.noaa.gov/nwps/v1/"
STATIONS = {"brml1": "07374000", "btrl1": "07374000", "mbcl1": "07374525", "smml1": "07381490", "mcgl1": "07381600"}
REACHES = {"19088319": "brml1", "15169567": "smml1", "22798749": "mbcl1"}
PRODUCTS = {"short_range": "shortRange", "medium_range": "mediumRange",
            "medium_range_blend": "mediumRangeBlend", "long_range": "longRange"}
FT3 = .3048**3


def distance(p, q):
    a, b = radians(p[0]), radians(q[0])
    del_lon = radians(p[1]-q[1])
    return 12742000 * asin(sqrt(sin((a-b)/2)**2 + cos(a)*cos(b)*sin(del_lon/2)**2))


def point(row):
    return row["latitude"], row["longitude"]


def station_positions():
    config = tomllib.loads((HERE.parents[2] / "regions/mississippi-atchafalaya/tidal.toml").read_text("utf8"))
    gauges = {r["inflow"]["site"]: (r["lat"], r["lon"]) for r in config["junctions"]
              if r.get("inflow", {}).get("source") == "usgs"}
    gauges.update({s["site"]: (s["lat"], s["lon"]) for s in config["stations"] if s["site"].startswith("073")})
    return gauges


def stageflow(source, site, received):
    fields = [k for k in ("primary", "secondary") if source[k + "Name"] in ("Flow", "River Discharge")
              and source[k + "Units"] == "kcfs"]
    ref = source["issuedTime"]
    rows = source["data"]
    issued = instant(ref) if rows else None
    if rows:
        assert issued <= received and source["wfo"] == site["wfo"]["abbreviation"]
        assert all(issued <= instant(v["generatedTime"]) <= received for v in rows)
    targets = [instant(x["validTime"]) for x in rows]
    assert targets == sorted(set(targets))
    flows = [] if len(fields) != 1 else [r[fields[0]] for r in rows]
    available = [(t, v) for t, v in zip(targets, flows) if t > received and isfinite(v) and v != -999]
    sufficient = len(available) >= 4 and available[-1][0] - received >= 48*H
    return dict(issued=issued, columns=[[source[k+"Name"], source[k+"Units"]] for k in ("primary", "secondary")],
                n=len(rows), stage_valid=sum(isfinite(r["primary"]) and r["primary"] != -999 for r in rows),
                sentinel=flows.count(-999), first=targets[0] if rows else None, last=targets[-1] if rows else None,
                valid_future_flow=len(available), sufficient=sufficient)


def inventory(folder):
    refs = checked(folder, "fetch.jsonl")
    points = station_positions()
    listed = read(folder/"gulf-box.json")["gauges"]
    assert len(listed) == len({r["lid"] for r in listed})
    nearby = {site: sorted(r["lid"] for r in listed if distance(point(r), pos) <= 1000)
              for site, pos in points.items()}
    records = {}
    for key, expected in STATIONS.items():
        meta, forecast = key+".json", key+"-forecast.json"
        station = read(folder/meta)
        lid = station["lid"]
        assert lid == key.upper() and refs[meta]["url"] == NWPS+"gauges/"+lid
        assert refs[forecast]["url"] == refs[meta]["url"] + "/stageflow/forecast"
        entry, = [r for r in listed if r["lid"] == lid]
        assert entry["name"] == station["name"]
        summary = stageflow(read(folder/forecast), station, refs[forecast]["retrieved"])
        records[key] = dict(name=station["name"], reported=station["usgsId"], configured=expected,
                            reach=station["reachId"], coordinates=list(point(station)),
                            separation_m=round(distance(point(station), points[expected])),
                            office=station["rfc"]["abbreviation"], wfo=station["wfo"]["abbreviation"],
                            accepted=station["usgsId"] == expected and summary["sufficient"], forecast=summary)
    return dict(receipts=refs, listed=len(listed), within_km=nearby, sites=records)


def series(data, receipt):
    reference = instant(data["referenceTime"])
    assert reference <= receipt and data["units"] == "ft³/s"
    times = [instant(v["validTime"]) for v in data["data"]]
    assert times and times == sorted(set(times)) and times[0] > reference
    values = [row["flow"] for row in data["data"]]
    assert all(isfinite(q) and q != -999 for q in values)
    future = [t for t in times if t > receipt]
    return dict(reference=reference, first=times[0], last=times[-1],
                step_hours=sorted({(b-a)/H for a, b in zip(times, times[1:])}),
                future=len(future), negative=sum(q < 0 for q in values), distinct=len(set(values)),
                repeated=sum(a == b for a, b in zip(values, values[1:])),
                eligible=len(future) >= 8 and future[-1]-future[0] >= 48*H and len(set(values)) > 1,
                units=data["units"], times=times, values=values)


def reach_capture(folder, gauge):
    refs = checked(folder, "fetch.jsonl")
    outlooks = {}
    for rid, code in REACHES.items():
        link = gauge["sites"][code]
        assert link["reported"] == link["configured"] and link["reach"] == rid
        base = NWPS + "reaches/" + rid
        meta = read(folder / (rid+".json"))
        assert refs[rid+".json"]["url"] == base and meta["reachId"] == rid
        assert link["name"].startswith(meta["name"] + " ")
        outputs = {}
        for query, product in PRODUCTS.items():
            filename = f"{rid}-{query}.json"
            item = read(folder/filename)
            assert refs[filename]["url"] == base + "/streamflow?series=" + query
            assert all(meta[k] == item["reach"][k] for k in ("reachId", "name", "latitude", "longitude"))
            assert not item["analysisAssimilation"]
            parts = {k: series(v, refs[filename]["retrieved"]) for k, v in item[product].items()}
            if product == "longRange":
                assert set(parts) == {"mean", *[f"member{i}" for i in range(1, 5)]}
                mean = parts["mean"]
                assert all(r["reference"] == mean["reference"] and r["times"] == mean["times"] for r in parts.values())
                errors = [abs(v - fmean(parts[f"member{i}"]["values"][j] for i in range(1, 5)))
                          for j, v in enumerate(mean["values"])]
                assert len(errors) == 120 and max(errors) < 1
            outputs[query] = parts
        outlooks[rid] = dict(gauge=link["reported"], name=meta["name"], point=list(point(meta)),
                             separation_m=round(distance(point(meta), link["coordinates"])), products=outputs)
    return dict(receipts=refs, reaches=outlooks)


def lists(folder):
    refs = checked(folder, "fetch.jsonl")
    results = {}
    for name in refs:
        tree = ElementTree.parse(folder / name)
        paths = [e.text for e in tree.findall(".//{*}CommonPrefixes/{*}Prefix")]
        keys = [{k: e.findtext("{*}"+k) for k in ("Key", "LastModified", "Size")}
                for e in tree.findall(".//{*}Contents")]
        results[name] = dict(long_ranges=[s for s in paths if "long_range_mem" in s], examples=keys[:2])
    return dict(receipts=refs, files=results)


if __name__ == "__main__":
    stations = HERE / "bulletins.json"
    forecasts = HERE / "nwm.json"
    archive = HERE / "listing.json"
    if len(sys.argv) == 4:
        data = inventory(Path(sys.argv[1]))
        save(stations, data)
        save(forecasts, reach_capture(Path(sys.argv[2]), data))
        save(archive, lists(Path(sys.argv[3])))
    gauge = read(stations)
    print(gauge["within_km"])
    for name, row in gauge["sites"].items():
        print(name, row["accepted"], row["forecast"]["sentinel"], row["forecast"]["stage_valid"])
    for key, site in read(forecasts)["reaches"].items():
        print(key, site["separation_m"], [(m, p["future"], p["negative"], p["repeated"], p["eligible"])
                                          for m, p in site["products"]["long_range"].items()])
        print(site["products"]["short_range"]["series"]["future"])
