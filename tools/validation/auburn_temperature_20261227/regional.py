"""Check all explicit regional temperature requests against the source and a stored snapshot."""
import argparse
from collections import Counter
import csv
from math import isclose, isfinite
from pathlib import Path
import tomllib
from urllib.parse import parse_qs, urlsplit

from auburn_source import HERE, checked, read, save
from intake_columbia import instant
from station_counts import H, START, END, SITES


def metadata(folder, refs, site):
    key = site+".json"
    doc = read(folder/key)
    api = urlsplit(refs[key]["url"])
    assert api.hostname == "api.waterdata.usgs.gov" and api.path.endswith("/time-series-metadata/items")
    q = parse_qs(api.query)
    assert q["parameter_code"] == ["00010"] and q["monitoring_location_id"] == ["USGS-"+site]
    assert doc["numberReturned"] == len(doc["features"]) and not any(r["rel"] == "next" for r in doc["links"])
    instruments = {}
    for rec in doc["features"]:
        s = rec["properties"]
        assert s["parameter_code"] == "00010" and s["monitoring_location_id"] == "USGS-"+site
        if s["statistic_id"] != "00011":
            continue
        assert s["unit_of_measure"] == "degC" and s["id"] == rec["id"] and rec["id"] not in instruments
        instruments[rec["id"]] = dict(xy=rec["geometry"]["coordinates"], label=s["sublocation_identifier"],
                                      start=s["begin_utc"], end=s["end_utc"], unit=s["unit_of_measure"],
                                      period=s["computation_period_identifier"], description=s["web_description"])
    return instruments


def scan(folder, refs, site):
    sensors = metadata(folder, refs, site)
    if not sensors:
        assert site == "12113000" and not read(HERE/"sources.json")["supported"]
        return dict(instruments=sensors, selected=None, present=0, missing=list(range(600)))
    key = site+".csv"
    api = urlsplit(refs[key]["url"])
    assert api.hostname == "api.waterdata.usgs.gov" and api.path.endswith("/continuous/items")
    q = parse_qs(api.query)
    assert q["parameter_code"] == ["00010"] and q["monitoring_location_id"] == ["USGS-"+site]
    assert q["limit"] == ["10000"] and list(map(instant, q["time"][0].split("/"))) == [START, END-1]
    times, good = {k: [] for k in sensors}, {k: set() for k in sensors}
    flags = {k: Counter() for k in sensors}
    with (folder/key).open(newline="", encoding="utf8") as f:
        for n, row in enumerate(csv.DictReader(f), 1):
            code = row["time_series_id"]
            assert n < 10000 and code in sensors and row["monitoring_location_id"] == "USGS-"+site
            assert row["statistic_id"] == "00011" and row["parameter_code"] == "00010"
            assert row["unit_of_measure"] == sensors[code]["unit"]
            assert all(isclose(float(row[k]), x, abs_tol=1e-7) for k, x in zip(("x", "y"), sensors[code]["xy"]))
            t = instant(row["time"])
            assert START <= t < END and (not times[code] or t > times[code][-1])
            times[code].append(t)
            status = row["approval_status"]
            if t % H:
                flags[code]["off_hour"] += 1
            elif row["qualifier"] or status not in ("Approved", "Provisional"):
                flags[code]["flagged"] += 1
            elif not row["value"] or not row["last_modified"]:
                flags[code]["missing"] += 1
            else:
                value = float(row["value"])
                assert isfinite(value) and -2 <= value <= 40
                flags[code][status] += 1
                good[code].add((t-START)//H)
    for code, seq in times.items():
        gaps = Counter(b-a for a, b in zip(seq, seq[1:]))
        sensors[code].update(flags=dict(flags[code]), hours=len(good[code]),
                             step_seconds={str(i): n for i, n in gaps.most_common()})
    # The operational USGS adapter selects the unlabelled series if several report.
    reporting = [k for k, ts in times.items() if ts]
    main = [k for k in sensors if not sensors[k]["label"]]
    selected, = reporting if len(reporting) == 1 else main
    assert selected in reporting and not sensors[selected]["label"]
    return dict(instruments=sensors, selected=selected, present=len(good[selected]),
                missing=sorted(set(range(600))-good[selected]))


def inventory(snapshot, observations):
    prior = read(HERE.parent/"field_outlook_20261227/inventory.json")["regions"]
    assert list(snapshot["counts"]) == list(SITES)
    assert snapshot["start"] == START and snapshot["end_exclusive"] == END
    todo = {(src, site) for src, group in SITES.items() for site in group}
    regions = {}
    for region, field in prior.items():
        cfg = tomllib.loads((HERE.parents[2]/"regions"/region/"region.toml").read_text("utf8"))
        release = {r["id"]: r["release_temperature"] for r in cfg["reaches"] if "release_temperature" in r}
        stations = {}
        for s in cfg.get("stations", []):
            if "water_temperature" not in s["quantities"]:
                continue
            src, site = s["source"], s["site"]
            todo.remove((src, site))
            stored = snapshot["counts"][src][site]
            assert stored["usable"] == 600-len(set(stored["missing_or_excluded"]))
            miss = set(stored["missing_or_excluded"])
            info = dict(source=src, name=s["name"], reach=s.get("reach"), stored=stored["usable"])
            if src == "usgs":
                seen = observations[site]
                lost = set(seen["missing"])
                assert seen["present"] == 600-len(lost)
                info.update(agency=seen["present"], agency_only=sorted(miss-lost), store_only=sorted(lost-miss))
                miss |= lost
            elif src == "rws":
                info["depth_cm"] = s.get("depth_cm")
            elif src == "cdec":
                info["duration"] = s.get("duration", "H")
            info.update(shared_hours=600-len(miss), passes=len(miss) <= 120)
            assert site not in stations
            stations[site] = info
        for reach, boundary in release.items():
            s = stations[boundary["site"]]
            assert s["source"] == boundary["source"] and s["reach"] == reach
            assert s.get("duration") == boundary.get("duration")
        fields = [name for name, r in field["reaches"].items() if "temperature" in r["quality"]]
        regions[region] = dict(issue=field["issue"], temperature=fields, releases=release,
                               weather_zones=len(cfg.get("river_temperature", {}).get("weather", [])),
                               requested=stations, passed=sum(s["passes"] for s in stations.values()))
    assert not todo and len(regions) == 9
    return regions


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    path = p.parse_args().folder
    docs = checked(path, "fetch.jsonl")
    checks = {k: scan(path, docs, k) for k in SITES["usgs"]}
    report = inventory(read(HERE/"counts.json"), checks)
    save(HERE/"regional.json", dict(receipts=docs, usgs=checks, regions=report))
    for name, group in report.items():
        print(name, group["passed"], len(group["requested"]), group["temperature"], group["weather_zones"])
        for k, item in group["requested"].items():
            if item["shared_hours"] < 600:
                print(k, item.get("agency"), item["stored"], item["shared_hours"])
