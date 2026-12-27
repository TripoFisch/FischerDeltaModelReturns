"""Trace alternate sensors to named river channels and count the exact hours available."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from math import ceil, isclose, isfinite
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from auburn_source import HERE, REGION, checked, read, save
from intake_columbia import H, instant

SITE = "12113390"
MONTHS = ("2025-01", "2025-07", "2026-07", "2026-12")


def sample(path, url, meta):
    api = urlsplit(url)
    params = parse_qs(api.query)
    assert api.hostname == "api.waterdata.usgs.gov" and api.path.endswith("/continuous/items")
    assert params["limit"] == ["10000"] and params["monitoring_location_id"] == ["USGS-"+SITE]
    assert params["parameter_code"] == ["00010"]
    start, end = map(instant, params["time"][0].split("/"))
    last = start-1
    rows, counts = [], Counter()
    with path.open(newline="", encoding="utf8") as f:
        for i, s in enumerate(csv.DictReader(f), 1):
            assert i < 10000 and s["time_series_id"] == meta["series"]
            assert s["monitoring_location_id"] == "USGS-"+SITE and s["parameter_code"] == "00010"
            assert s["statistic_id"] == "00011" and s["unit_of_measure"] == "degC"
            assert all(isclose(float(s[k]), x, abs_tol=1e-7) for k, x in zip(("x", "y"), meta["xy"]))
            t = instant(s["time"])
            assert start <= t <= end and last < t
            last = t
            if t % H:
                counts["off_hour"] += 1
            elif s["qualifier"] or s["approval_status"] not in ("Provisional", "Approved"):
                counts["flagged"] += 1
            elif not s["value"] or not s["last_modified"]:
                counts["missing"] += 1
            else:
                value = float(s["value"])
                assert isfinite(value) and -2 <= value <= 40
                m = datetime.fromisoformat(s["last_modified"])
                assert m.tzinfo is not None
                counts[s["approval_status"]] += 1
                rows.append([t, value, ceil(m.timestamp())])
    return start, end, dict(counts), rows


def audit(folder):
    from fdmr_geo import nearest_on_line
    refs = checked(folder, "fetch.jsonl")
    source = read(folder/"green.json")
    assert not any(row["rel"] == "next" for row in source["links"])
    assert source["numberReturned"] == len(source["features"])
    network = read(REGION/"tidal.json")
    lines = {row["id"]: row["coords"] for row in network["channels"]
             if row["id"].startswith(("duwamish-", "harbor-island-"))}
    lines["green"] = read(REGION/"green.json")["coords"]
    candidates = []
    for record in source["features"]:
        s = record["properties"]
        if s["statistic_id"] != "00011":
            continue
        assert s["parameter_code"] == "00010" and s["unit_of_measure"] == "degC"
        xy = record["geometry"]["coordinates"]
        offset, channel = min((nearest_on_line(line, tuple(xy))[2], key) for key, line in lines.items())
        site = s["monitoring_location_id"].removeprefix("USGS-")
        report = dict(site=site, series=record["id"], xy=xy, offset_m=round(offset, 2), channel=channel,
                      start=s["begin_utc"], end=s["end_utc"], sublocation=s["sublocation_identifier"])
        if site in (SITE, "12113415"):
            loc = read(folder/(site+".json"))
            assert loc["geometry"] == record["geometry"] and loc["properties"]["id"] == "USGS-"+site
            report["name"] = loc["properties"]["monitoring_location_name"]
            assert "DUWAMISH" in report["name"] and channel == "duwamish-upper-fischer"
        report["eligible"] = bool(offset <= 250 and report["start"] and report["end"]
                                  and report["start"][:4] < "2020" and report["end"][:4] >= "2026")
        candidates.append(report)
    chosen, = [row for row in candidates if row["eligible"]]
    assert chosen["site"] == SITE and chosen["channel"] == "duwamish-upper-fischer"
    windows = {}
    for month in MONTHS:
        file = f"golf-{month}.csv"
        a, b, status, water = sample(folder/file, refs[file]["url"], chosen)
        expected = (25 if month == "2026-12" else 31)*24
        assert a == instant(month+"-01T00:00Z") and b+1-a == H*expected
        windows[month] = dict(expected=expected, present=len(water), status=status, ok=len(water) >= .8*expected)
    return dict(receipts=refs, catalogue=source["numberReturned"], candidates=candidates,
                selected=chosen, windows=windows, eligible=all(row["ok"] for row in windows.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    result = audit(p.parse_args().folder)
    save(HERE/"alternate.json", result)
    print(result["selected"], result["windows"], result["eligible"])
