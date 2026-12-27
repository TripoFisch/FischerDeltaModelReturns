"""Verify delivery using frozen summaries. No station or model runs are opened."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import re

from check_issued import LIMITS, REGIONS, RELEASE, salt_ok

HERE = Path(__file__).resolve().parent
END = datetime.fromisoformat("2026-12-27T15:00:00+00:00")


def read(path):
    return json.loads(path.read_bytes())


def first_valid(receipts):
    accepted = {}
    previous = None
    for item in receipts:
        time = datetime.fromisoformat(item["time"])
        assert item["release"] == RELEASE and time <= END and (previous is None or time > previous)
        assert set(item["regions"]) == set(REGIONS) - accepted.keys()
        previous = time
        for name, row in item["regions"].items():
            assert re.fullmatch("[a-f0-9]{64}", row["index"])
            assert datetime.fromisoformat(row["issue"]) <= time
            assert set(row["expected"]) == {"code", "region"}
            assert row["new"] == all(row["version"][k] == v for k, v in row["expected"].items())
            if row["new"]:
                accepted[name] = row
    return accepted


def audit(receipts):
    accepted = first_valid(receipts)
    earlier = read(HERE.parent / "network_salt_units_20261227/issued.json")["published"]
    old_flow = read(HERE.parent / "network_weather_20261227/inventory.json")["regions"]["bosporus"]
    old_reports = read(HERE.parent / "field_release_20261227/chrome.json")["regions"]
    water = {}
    totals = Counter()
    earlier_counts = Counter()
    reports = {}
    errors = []
    for region in REGIONS:
        prior = old_reports[region].get("habitat") or {}
        earlier_counts.update(prior.get("counts", {}))
        if region not in accepted:
            errors.append(region + " missing new issue")
            continue
        row = accepted[region]
        if region in LIMITS:
            s = row["salt"]
            water[region] = dict(old_max=earlier[region]["salinity"]["high"], new_max=s["high"],
                                 issue=row["issue"], tidal=row["tidal_now"], cells=s["total"])
            if not (salt_ok(region, s) and s["ok"] and 0 <= row["tidal_now"] - s["time"] < 900):
                errors.append(region + " salt")
        if region == "bosporus":
            r = row["runoff"]
            old = old_flow["junctions"]["halic-head"]["after"]
            water[region]["runoff"] = dict(before=old, low=r["low"], high=r["high"], count=r["total"])
            if not (r["ok"] and r["grid"] and r["unit"] == "m3/s" and r["valid"] == r["total"] == 192
                    and r["low"] > 0 and any("modelled rainfall and runoff" in s for s in r["notes"])):
                errors.append("Golden Horn flow")
        habitat = row.get("habitat")
        if (habitat is None) != (region == "rhine-meuse"):
            errors.append(region + " habitat report")
        if habitat:
            counts = habitat["counts"]
            if habitat["mismatches"] or not counts or not sum(counts.values()):
                errors.append(region + " habitat states")
            reports[region] = counts
            totals.update(counts)
    return dict(issues={k: row["issue"] for k, row in accepted.items()}, water=water,
                earlier_counts=dict(earlier_counts), counts=dict(totals), reports=reports,
                errors=errors, passed=not errors)


if __name__ == "__main__":
    result = audit(read(HERE / "receipts.json"))
    print(json.dumps(result, indent=2))
    assert result == read(HERE / "summary.json")
