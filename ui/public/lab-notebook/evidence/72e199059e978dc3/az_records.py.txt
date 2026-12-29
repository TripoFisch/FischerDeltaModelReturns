"""Use the original JSON timestamps. Compare the two possible clock interpretations."""

import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from clock_source import autumn
from of_sources import UNITS, decode
from source_hours import H, stamp

from az_source import CACHE, OLD, YEARS, check, digest, inventory, save

EXPECTED = ("TFB20", "TAB15", "TAB272", "ORF20", "ORF25", "FRA25")


def decode_stamp(r):
    assert r["date"] == r["obsDate"]
    s = int(r["SENSOR_NUM"])
    k = r["stationId"] + str(s)
    assert r["units"].strip() == UNITS[s]
    t = stamp(datetime.strptime(r["date"], "%Y-%m-%d %H:%M").isoformat())
    return k, t, (decode(r, s), (r["dataFlag"] or "").strip())


def records(y):
    archive = {}
    receipts = {}
    names = {k: Counter() for k in EXPECTED}
    collected = {k: {} for k in EXPECTED}
    for name, url in inventory(y):
        path = CACHE / (name + ".bin")
        info = json.loads(path.with_suffix(".receipt").read_bytes())
        assert (
            info["sha256"] == digest(path)
            and info["url"] == url
            and info["status"] == 200
        )
        receipts[name] = info
        for row in json.loads(path.read_bytes()):
            assert row["durCode"].lower() == name[-1]
            key, t, value = decode_stamp(row)
            assert stamp(f"{y}-07-22") <= t <= stamp(f"{y}-11-21")
            assert t % 900 == 0
            bucket = collected[key]
            if t in bucket:
                names[key]["duplicate"] += 1
                assert bucket[t] == value
            bucket[t] = value
    for end in ("h", "e", "FRA"):
        p = (
            OLD / f"branch-{y}-07-05-{end}.bin"
            if end != "FRA"
            else Path(os.environ["BIOCACHE"]) / f"fra-{y}-H.bin"
        )
        for r in json.loads(p.read_bytes()):
            name = r["stationId"] + str(r["SENSOR_NUM"])
            if name not in collected:
                continue
            key, t, pair = decode_stamp(r)
            if t in collected[key]:
                names[key]["prior_matched"] += 1
                if collected[key][t] != pair:
                    names[key]["prior_different"] += 1
    for key, series in collected.items():
        assert series
        sz = names[key]
        for n, (value, flag) in series.items():
            tag = "missing" if value is None else ("flagged" if flag else "valid")
            sz[tag] += 1
            if n % H == 0:
                sz[tag + "_whole"] += 1
        archive[key] = {
            **sz,
            "start": min(series),
            "end": max(series),
            "distinct": len(series),
        }
    return collected, {"receipts": receipts, "stations": archive}


def hourly(y, series, mode="main"):
    civil = mode == "civil"
    pivot = int(autumn(y).replace(tzinfo=UTC).timestamp()) + 9 * H
    t = np.arange(stamp(f"{y}-07-23") + H, stamp(f"{y}-11-20") + H, H)
    result = {}
    flags = {}
    for key, table in series.items():
        shifts = {n - H if civil and n < pivot else n: v for n, v in table.items()}
        assert len(shifts) == len(table)
        rows = [shifts.get(i, (None, "")) for i in t]
        result[key] = np.array([v for v, _ in rows], float).reshape(-1, 24)
        flags[key] = np.array([bool(f) for _, f in rows]).reshape(-1, 24)
    return t[23::24], result, flags, pivot


def verify(y):
    stations, summary = records(y)
    t, a, q, p = hourly(y, stations)
    summary["complete_clean_days"] = {
        k: (np.isfinite(v) & ~q[k]).all(-1).sum() for k, v in a.items()
    }
    summary["clock_utc"] = {"day_ends": t, "transition": p}
    save(f"archive-{y}", summary)
    print(
        y,
        "clean",
        summary["complete_clean_days"],
        "differences",
        [r.get("prior_different", 0) for r in summary["stations"].values()],
    )


if __name__ == "__main__":
    check("pre")
    for year in YEARS:
        verify(year)
