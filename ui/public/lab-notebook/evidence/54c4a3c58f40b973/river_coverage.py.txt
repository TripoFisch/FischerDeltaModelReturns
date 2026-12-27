"""Verify named USGS waterways and count only fully supported hourly samples."""
import argparse
from collections import Counter
import csv
from math import isfinite, isclose
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from river_stations import CODES, HERE, checked, read, save
from intake_columbia import H, instant, month_summary

MONTHS = ("2024-01", "2024-07", "2025-01", "2025-07", "2026-12")
MATCH = {"07374000": ("ms-br-don", "Mississippi River at Baton Rouge"),
         "07381600": ("mc-to-bay", "Lower Atchafalaya River at Morgan City")}
REJECT = "295124089542100"


def selected(point, site, name):
    candidate = MATCH.get(site)
    return bool(point["eligible"] and candidate and point["channel"] == candidate[0] and name.startswith(candidate[1]))


def inspect(folder, site, code, month, sensor, pos, refs):
    filename = f"{site}-{code}-{month}.csv"
    url = urlsplit(refs[filename]["url"])
    args = parse_qs(url.query)
    assert url.hostname == "api.waterdata.usgs.gov" and url.path.endswith("/continuous/items")
    assert args["monitoring_location_id"] == ["USGS-" + site] and args["parameter_code"] == [code]
    start, stop = map(instant, args["time"][0].split("/"))
    assert start == instant(month + "-01T00:00Z") and stop+1 == start + H*24*(25 if month == "2026-12" else 31)
    hours, seen, flags = {}, set(), Counter()
    with (folder / filename).open(encoding="utf8", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 1):
            assert i < 10000 and r["time_series_id"] == sensor["id"]
            assert r["monitoring_location_id"] == "USGS-" + site and r["parameter_code"] == code
            assert r["statistic_id"] == "00011" and r["unit_of_measure"] == CODES[code]
            assert all(isclose(float(r[k]), x, abs_tol=1e-7) for k, x in zip(("x", "y"), pos))
            t = instant(r["time"])
            assert start <= t <= stop and t not in seen
            seen.add(t)
            if t % H:
                flags["off_hour"] += 1
            elif r["qualifier"] or r["approval_status"] not in {"Approved", "Provisional"}:
                flags["flagged"] += 1
            elif not r["value"] or not isfinite(float(r["value"])):
                flags["invalid"] += 1
            else:
                value = float(r["value"])
                assert (-2 <= value <= 40) if code == "00010" else (value >= 0)
                hours[t] = value
                flags[r["approval_status"]] += 1
    return month_summary(month.replace("-", ""), hours) | dict(flags=dict(flags))


def adequate(t):
    return all(any(t[m]["adequate"] for m in MONTHS if m.endswith(end)) for end in ("01", "07", "12"))


def calculate(folder):
    catalog = read(HERE / "sites.json")
    refs = checked(folder, "fetch.jsonl")
    names = {}
    for file in refs:
        if not file.endswith(".json"):
            continue
        site = file[:-5]
        meta = read(folder / file)
        assert meta["properties"]["id"] == "USGS-" + site and meta["geometry"]["type"] == "Point"
        names[site] = meta["properties"]["monitoring_location_name"]
        if site in catalog["points"]:
            assert meta["geometry"]["coordinates"] == catalog["points"][site]["lon_lat"]
    assert "Caernarvon Outfall Channel" in names[REJECT]
    assert not any("90860" in r for r in catalog["usgs"].values())
    geometry = {s: p for s, p in catalog["points"].items() if p["eligible"]}
    assert geometry.keys() == {*MATCH, REJECT}
    eligible = {}
    for site, p in geometry.items():
        if not selected(p, site, names[site]):
            continue
        report = {}
        for code in ("00010", "00095"):
            sensor, = catalog["usgs"][site][code]
            report[code] = {month: inspect(folder, site, code, month, sensor, p["lon_lat"], refs) for month in MONTHS}
        report["paired_salinity_hours"] = 0
        report["thermal"] = adequate(report["00010"])
        eligible[site] = report
    assert eligible.keys() == MATCH.keys()
    # Morgan City is below the inlet, whereas Baton Rouge supplies inflow.
    candidate = next((s for s in ("07381600", "07374000") if eligible[s]["thermal"]), None)
    return dict(receipts=refs, names=names, eligible=eligible, temperature_only=candidate)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    result = calculate(p.parse_args().folder)
    save(HERE / "coverage.json", result)
    for code, g in result["eligible"].items():
        print(code, g["thermal"], [[h["present"] for h in g[q].values()] for q in ("00010", "00095")])
    print(result["temperature_only"])
