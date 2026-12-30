"""Paired comparisons on the same three airports. No tuning or station forcing."""

from collections import defaultdict
import json
import math
from pathlib import Path
import sqlite3
import sys
from availability import HERE, ISSUES, ROOT, stamp
from single import NAMES
from sites import STATIONS, locations
from truth import values, points, score, FIELDS, CFG
from fdmr_runner import delta
from statistics import fmean


def summarize(records):
    return {
        key: {
            name: score([(r[pos], r[2]) for r in data])
            for pos, name in enumerate(("centre", "local"))
        }
        for key, data in records.items()
    }


def main():
    refs = json.loads((HERE / "sites.json").read_bytes())
    frozen = (ROOT / "driver.json").read_bytes()
    assert (
        stamp(frozen)
        == json.loads((HERE / "driver.json").read_bytes())["driver_sha256"]
    )
    driver = json.loads(frozen)
    cfg = delta.load(CFG)["temperature"]
    airports = {s["nws"]: s for s in cfg["stations"] if "nws" in s}
    assert list(airports) == STATIONS
    conn = sqlite3.connect(
        Path(sys.argv[2]).resolve().as_uri() + "?mode=ro&immutable=1", uri=True
    )
    conn.execute("pragma query_only=on")
    overall = defaultdict(list)
    all_sites = {s: defaultdict(list) for s in STATIONS}
    results = {}
    for origin, metadata in zip(ISSUES, refs["sources"], strict=True):
        tag = origin.strftime("%m-%d")
        core = driver[tag]
        issue = core["origin"]
        assert issue == int(origin.timestamp())
        points_at_sites, record = locations(origin, refs["stations"])
        assert metadata == record
        pooled = defaultdict(list)
        pair = {}
        for station, point in zip(STATIONS, points_at_sites, strict=True):
            matched = defaultdict(list)
            for code, field in NAMES.items():
                assert field in FIELDS
                obs = values(conn, airports[station], field, issue, issue + 336 * 3600)
                for central in core["points"]:
                    ts = central["t"]
                    h = (ts - core["cycle"]) // 3600
                    if h % 6:
                        continue
                    raw = points(obs, ts)
                    v = point["hourly"][code][h]
                    if not raw or v is None or not math.isfinite(v):
                        continue
                    x = v / 100 if field == "cloud_cover" else v
                    triple = (central[field], x, fmean(raw))
                    for group in (matched, pooled, overall, all_sites[station]):
                        group[field].append(triple)
            pair[station] = summarize(matched)
        results[tag] = dict(scores=summarize(pooled), sites=pair)
        print(tag, results[tag]["scores"]["dew_point"])
    conn.close()
    report = dict(
        by_issue=results,
        pooled=summarize(overall),
        sites={site: summarize(obs) for site, obs in all_sites.items()},
    )
    print(report["pooled"])
    (HERE / "paired.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
