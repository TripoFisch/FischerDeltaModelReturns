"""Offline recheck of genuine public release summaries. No synthetic issues.

Usage from repository root with PYTHONPATH=python and the project bindings:
  python tools/validation/score_coverage_20261230/check.py PATH_TO_FROZEN_INPUTS
Add --published-copy to recheck the bundled public calendars offline, without
downloading third-party data. This mode reuses already recorded IOC totals.
Writes private calendar fixtures under INPUTS/demo/ and a compact JSON receipt
on stdout. If originals have rotated, use the attached input hashes to identify
the mismatch. Do not compare reports from different dates as trends in skill.
"""

import copy
import gzip
import hashlib
import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path

from fdmr_adapters.ispra import IOC_BASE, radar_samples
from fdmr_runner.tidal_history import extend

ROOT = Path(__file__).resolve().parents[3]
INPUT = Path(sys.argv[1])
HERE = Path(__file__).parent
copied = "--published-copy" in sys.argv[2:]
if copied:
    originals = json.loads(gzip.decompress((HERE / "published.json.gz").read_bytes()))
    recorded = json.loads((HERE / "receipts.json").read_bytes())
records = {
    "basis": "2.1.4 public report summaries and IOC radar, UTC",
    "inputs": {},
    "regions": {},
}


def load(name, url):
    path = INPUT / (name + ".json")
    b = originals[name].encode() if copied else path.read_bytes()
    records["inputs"][name] = {
        "url": url,
        "bytes": len(b),
        "sha256": hashlib.sha256(b).hexdigest(),
    }
    if copied:
        assert records["inputs"][name] == recorded["inputs"][name]
    return json.loads(b)


def radar():
    stations = load("stations", IOC_BASE + "?query=stationlist&format=json")
    result = {}
    for key in ("ista", "ista-early", "sile", "yalo"):
        site = key.split("-")[0]
        (station,) = (r for r in stations if r["Code"] == site and r["sensor"] == "rad")
        assert station["units"] == "M" and station["UTCOffset"] == 0
        start = (
            "2026-12-03T00:00:00" if key.endswith("early") else "2026-12-27T00:00:00"
        )
        stop = "2026-12-05T23:59:59" if key.endswith("early") else "2026-12-29T23:59:59"
        rows = load(
            key,
            f"{IOC_BASE}?query=data&code={site}&format=json&timestart={start}&timestop={stop}",
        )
        times = [
            int(datetime.fromisoformat(v).replace(tzinfo=UTC).timestamp())
            for v in [start, stop]
        ]
        valid = list(radar_samples(rows, *times))
        result[key] = {
            "raw": len(rows),
            "quarter_hours": len(valid),
            "provider_last": station["lasttime"],
            "last_matched_time": max((t for t, value in valid), default=None),
        }
    assert result["ista"]["raw"] == 0
    assert result["ista-early"]["last_matched_time"] == int(
        datetime.fromisoformat(result["ista"]["provider_last"])
        .replace(tzinfo=UTC)
        .timestamp()
    )
    return result


def calendar(region):
    root = f"https://tripofisch.com/sturgeon/{region}/data/{region}/validation/"
    before = load(region + "-forecasts", root + "forecasts.json")
    tidal = load(region + "-tidal-forecasts", root + "tidal-forecasts.json")
    # Different report jobs. Record both dates. Assemble an offline copy
    # at the later scoring time, preserving each existing issue and target.
    fc = copy.deepcopy(before)
    fc["generated"] = max(fc["generated"], tidal["generated"])
    added = extend(fc, tidal, ROOT / "regions" / region)
    n = len(before["rows"])
    assert (
        fc["rows"][:n] == before["rows"]
        and fc["points"][: len(before["points"])] == before["points"]
    )
    rows = [dict(zip(fc["columns"], row, strict=True)) for row in fc["rows"][n:]]
    assert added == len(rows) and all(
        r["lead_days"] == 1
        and r["kind"] == "tidal"
        and not r["persistence_n"]
        and not r["source_n"]
        for r in rows
    )
    sites = {}
    for s in tidal["stations"]:
        score = s["scores"]["next_day"]
        cells = [r for r in rows if fc["points"][r["point"]]["site"] == s["site"]]
        count = sum(r["n"] for r in cells)
        assert count == (score["n"] if score else 0)
        if score:
            rms = math.sqrt(math.fsum(r["n"] * r["rmse"] ** 2 for r in cells) / count)
            assert abs(rms - score["rmse"]) <= 0.0011
        sites[s["site"]] = {
            "name": s["name"],
            "role": s["role"],
            "measure": s["measure"],
            "unit": "m3/s" if s["measure"] == "flow" else "cm",
            "n": count,
            "days": len(cells),
            "rmse": score["rmse"] if score else None,
            "cells": [
                {k: row[k] for k in ("issue_day", "target_day", "n", "rmse", "bias")}
                for row in cells
            ],
        }
    assert sum(r["days"] for r in sites.values()) == added
    dest = INPUT / "demo" / region
    dest.mkdir(exist_ok=True, parents=True)
    # Use the old report for the day errors. Add the later catalogue timestamp
    # only as a labelled demonstration of the provider outage message.
    if region == "bosporus":
        (station,) = (s for s in tidal["stations"] if s["site"] == "ista")
        stamp = datetime.fromisoformat(records["ioc"]["ista"]["provider_last"]).replace(
            tzinfo=UTC
        )
        station["provider_last"] = int(stamp.timestamp())
    for key, doc in (("forecasts", fc), ("tidal-forecasts", tidal)):
        (dest / (key + ".json")).write_text(json.dumps(doc, allow_nan=False))
    return {
        "ordinary_generated": before["generated"],
        "tidal_generated": tidal["generated"],
        "ordinary_rows": n,
        "added_next_day_rows": added,
        "gauges": sites,
    }


if copied:
    records["ioc"] = recorded["ioc"]
    records["ioc_source"] = (
        "IOC results copied from receipts.json, calendar checks rerun"
    )
else:
    records["ioc"] = radar()
for cfg in sorted((ROOT / "regions").glob("*/tidal_scores.toml")):
    name = cfg.parent.name
    records["regions"][name] = calendar(name)
if copied:
    assert records["regions"] == recorded["regions"]
print(json.dumps(records, indent=2, ensure_ascii=False, allow_nan=False))
