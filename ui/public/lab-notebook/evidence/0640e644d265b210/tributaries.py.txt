"""Verify upstream identities and select the latest sufficiently early hydrographs by clock."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "green_passaic_20261227"
sys.path.insert(0, str(PRIOR))
from intake_rivers import H, DAY, column, stamp, valid

IDS = {"PPPN4": "01388500", "PPTN4": "01388000", "WNQN4": "01387000", "MCPN4": "01382500"}
CONTROL = ("CAMN4", "PINN4", "LTFN4")
DATES = {"autumn": ("2026-10-01", "2026-12-01"), "december": ("2026-12-14", "2026-12-24")}


def read(path):
    return json.loads(path.read_bytes())


def save(name, data):
    path = HERE / name
    if path.exists():
        assert read(path) == data
    else:
        with path.open("xb") as f:
            f.write((json.dumps(data, indent=2, allow_nan=False) + "\n").encode())


def curves(path):
    batches = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            site = row["station"]
            field = column(row["primaryname"], row["primaryunits"], row["secondaryname"], row["secondaryunits"])
            issued = stamp(row["issued[UTC]"])
            when = stamp(row["forecast_valid[UTC]"])
            value = row[field + "_value"]
            batches[site][issued].append([when, float(value) if value else None])
    result = {}
    for lid, series in batches.items():
        result[lid] = []
        for issue, points in sorted(series.items()):
            points.sort(key=lambda p: p[0])
            good = all(v is not None for t, v in points) and valid(points, issue)
            result[lid].append(dict(issued=issue, valid=good, kcfs=points))
    return result


def capture(folder):
    receipts = {}
    for row in map(json.loads, (folder / "fetch.jsonl").read_bytes().splitlines()):
        name = row.pop("name")
        assert Path(name).name == name and name not in receipts
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == row["sha256"]
        receipts[name] = row
    stations = {}
    for site, code in IDS.items():
        name = f"{site}.json"
        assert receipts[name]["url"] == "https://api.water.noaa.gov/nwps/v1/gauges/" + site
        meta = read(folder / name)
        assert meta["lid"] == site and meta["usgsId"] == code
        stations[site] = {key: meta[key] for key in ("lid", "usgsId", "name", "latitude", "longitude", "wfo", "rfc")}
    archive = {}
    for period in DATES:
        file = period + ".csv"
        assert receipts[file]["url"].endswith("&fmt=csv&kind=forecasts&tz=UTC")
        archive[period] = curves(folder / file)
    assert set(archive["december"]) == set(IDS)
    archive["december"].update(read(PRIOR / "later-inputs.json")["issues"])
    assert all(set(series) == set(IDS) | set(CONTROL) for series in archive.values())
    return dict(receipts=receipts, stations=stations, archive=archive)


def select(rows, start):
    candidates = [r for r in rows if 6 * H <= start - r["issued"] <= 36 * H]
    if not candidates:
        return dict(qualified=False, reason="no eligible issue")
    row = max(candidates, key=lambda r: r["issued"])
    result = dict(issued=row["issued"], age_hours=round((start - row["issued"]) / H, 4))
    curve = row["kcfs"]
    if not row["valid"] or not valid(curve, row["issued"]):
        return result | dict(qualified=False, reason="invalid hydrograph")
    first, last = curve[0][0], curve[-1][0]
    result.update(first=first, last=last, remaining_hours=round((last - start) / H, 4))
    if not first <= start <= last:
        return result | dict(qualified=False, reason="no bracket")
    if last < start + 48 * H:
        return result | dict(qualified=False, reason="short")
    return result | dict(qualified=True)


def analyze(data):
    groups = {}
    for period, (a, b) in DATES.items():
        issues = data["archive"][period]
        starts = []
        for day in range(stamp(a + " 00:00"), stamp(b + " 00:00"), DAY):
            official = [r for r in issues["LTFN4"] if day <= r["issued"] < day + DAY]
            if not official:
                starts.append(dict(day=day, reason="no target issue"))
                continue
            row = min(official, key=lambda r: r["issued"])
            c = row["issued"]
            if not row["valid"] or not valid(row["kcfs"], c):
                starts.append(dict(day=day, reason="incomplete target"))
                continue
            inputs = {site: select(rows, c) for site, rows in issues.items() if site != "LTFN4"}
            starts.append(dict(day=day, origin=c, inputs=inputs))
        counts = {lid: sum(s.get("inputs", {}).get(lid, {}).get("qualified", False) for s in starts)
                  for lid in issues if lid != "LTFN4"}
        groups[period] = dict(counts=counts, starts=starts, supported=counts["PPPN4"] >= (6 if period == "december" else 30))
    return groups


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    a = p.parse_args()
    if a.folder:
        save("upstream.json", capture(a.folder))
    results = analyze(read(HERE / "upstream.json"))
    save("support.json", results)
    for k, g in results.items():
        print(k, g["supported"], g["counts"], sum("origin" in s for s in g["starts"]))
