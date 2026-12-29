"""Riffle acquisition and strict cross-check, with no automatic backfill."""

import re
import sys
from collections import Counter
from datetime import datetime

import numpy as np
from source_hours import H, clock, measure, stamp

from spawn_inputs import CACHE, SITES, data, read, save


def metadata():
    sites = {}
    input_meta = read("stations")
    for s in SITES:
        t = (CACHE / ("station-" + s + ".bin")).read_text()

        def flatten(line):
            return re.sub(r"\s+", " ", re.sub(r"<[^>]*>|&#176", " ", line)).strip()

        name = next((flatten(line) for line in t.splitlines() if "<h2>" in line), None)
        coords = next(
            (flatten(line) for line in t.splitlines() if ">Latitude<" in line), None
        )
        description = [
            flatten(line) for line in t.splitlines() if "<td align=left><b>" in line
        ]
        sites[s] = {
            "url": input_meta[s]["url"],
            "station": name,
            "coordinates": coords,
            "sensors": description,
        }
    save("identity", sites)


def load(y, d, variant="main"):
    assert y in (2021, 2022, 2023, 2024, 2026)
    v = read("riffle-" + str(y))[d]
    import json

    body = (CACHE / v["cache"]).read_bytes()
    import hashlib

    assert hashlib.sha256(body).hexdigest() == v["sha256"]
    return unpack(json.loads(body), y, variant)


def unpack(rows, y, variant):
    t = clock(y)
    keep = t <= (stamp(f"{y}-07-31"))
    pivot = t[keep][-1]
    values = np.full(len(t), np.nan)
    status = np.zeros(len(t), bool)
    flags = Counter()
    for r in rows:
        assert r["stationId"] == "FRA" and r["date"] == r["obsDate"]
        u = stamp(datetime.strptime(r["date"], "%Y-%m-%d %H:%M").isoformat())
        if variant == "civil":
            u -= H
        if not t[0] <= u <= pivot or u % H:
            continue
        i = (u - t[0]) // H
        assert t[i] == u
        v = measure(r, 25)
        if v is None:
            flags["invalid"] += 1
            continue
        flag = (r["dataFlag"] or "").strip()
        flags[flag or "empty"] += 1
        assert not np.isfinite(values[i])
        values[i] = v
        status[i] = bool(flag)
    meta = {
        "hours": int(keep.sum()),
        "valid": int(np.isfinite(values).sum()),
        "flags": dict(flags),
        "flagged": int(status.sum()),
    }
    return values, status, meta


def collect(y):
    log = {}
    samples = {}
    for d in ("H", "E"):
        key = f"fra-{y}-{d}"
        rows, item = data(("FRA",), 25, d, y, "05-12", "08-02", key)
        v, _, stats = unpack(rows, y, "main")
        samples[d] = v
        log[d] = {
            **item,
            "cache": key + ".bin",
            "samples": len(rows),
            "coverage": stats,
        }
    a, b = map(samples.get, ("H", "E"))
    mask = np.isfinite(a + b)
    diffs = abs(a - b)[mask]
    log["overlap"] = {
        "n": len(diffs),
        "different": int((diffs > 1e-8).sum()),
        "maximum": float(diffs.max()) if diffs.size else None,
        "mean": float(diffs.mean()) if diffs.size else None,
    }
    save(f"riffle-{y}", log)
    print(y, log["H"]["coverage"], log["E"]["coverage"], log["overlap"], flush=True)


if __name__ == "__main__":
    metadata()
    if sys.argv[1:] == ["dev"]:
        for y in (2021, 2022, 2023):
            collect(y)
    elif sys.argv[1:] == ["replay"]:
        for y in (2021, 2022, 2023, 2024, 2026):
            collect(y)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_spawn import verify

        verify()
        for y in (2024, 2026):
            collect(y)
    else:
        raise ValueError("Specify dev, challenge or offline replay")
