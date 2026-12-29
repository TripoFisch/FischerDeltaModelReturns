"""Independent reconstruction of the Feather River release and discharge clocks."""

import gzip
import json
import os
from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VAL = HERE.parent
OF = VAL / "bay_feather_outlets_20261229"
GRID = VAL / "bay_gridley_boundary_20261229"
TS = VAL / "bay_thermal_source_20261229"
BIO = VAL / "bay_spawn_exposure_20261229"
HP = VAL / "bay_habitat_path_20261229"
CACHE = {k: Path(os.environ[k]) for k in ("OFRAW", "GRCACHE", "RAWST", "BIOCACHE")}
YEARS = (2023, 2024, 2026)
H = 3600
DAY = 24 * H
CFS = 0.028316846592
AF = 1233.48183754752
ROLES = {
    "THA85": "total",
    "GRL20": "flow",
    "GRL1": "stage",
    "FSB20": "below",
    "TFB20": "barrier",
    "TFB46": "volume",
    "ORF20": "hatch",
    "TAB272": "outlet",
    "TAB15": "stock",
}
UNITS = {
    1: ("E", "FEET", 0.3048),
    85: ("H", "CFS", CFS),
    272: ("H", "AF", AF / H),
    46: ("H", "AF", AF / H),
    15: ("H", "AF", AF),
}


def read(name, base=HERE):
    return json.loads((base / (name + ".json")).read_bytes())


def save(name, row):
    (HERE / (name + ".json")).write_text(
        json.dumps(row, indent=1, default=lambda x: x.item(), allow_nan=False) + "\n"
    )


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def utc(day):
    return int(datetime.fromisoformat(day).replace(tzinfo=UTC).timestamp())


def stamp(day):
    return utc(day) + 8 * H


def iso(t):
    return datetime.fromtimestamp(int(t), UTC).isoformat()


def binned(y):
    assert y in YEARS
    return np.arange(stamp(f"{y}-05-12") + H, stamp(f"{y}-07-31") + 1, H)


def files(year):
    assert year in YEARS
    prior = read(f"source-{year}", TS)["receipts"]
    for key, item in prior.items():
        if (
            not any(p in key for p in ("-THA-85", "-GRL-20"))
            or key[:10] > f"{year}-07-31"
        ):
            continue
        yield "RAWST", key + ".json.gz", item
    for k, item in read(f"water-{year}", GRID).items():
        if not k.endswith("-2"):
            yield "GRCACHE", item["path"], item
    for k, item in read(f"support-{year}", OF)["receipts"].items():
        yield "OFRAW", k + ".bin", item


def openings(y, civil=False):
    times = binned(y)
    ts = np.arange(times[0] - 2700, times[-1] + 1, H // 4)
    tallies = {k: Counter() for k in ROLES.values()}
    seen = {}
    allvalues = {k: np.full(len(ts), np.nan) for k in ROLES.values()}
    flags = {k: np.zeros(len(ts), bool) for k in ROLES.values()}
    receipts = {}
    for folder, name, meta in files(y):
        path = CACHE[folder] / name
        raw = path.read_bytes()
        b = gzip.decompress(raw) if name.endswith(".gz") else raw
        assert sha256(b).hexdigest() == meta["sha256"] and meta["bytes"] == len(b)
        receipts[folder + "/" + name] = meta | {"file_sha256": sha256(raw).hexdigest()}
        for row in json.loads(b):
            n = int(row["SENSOR_NUM"])
            index = row["stationId"] + str(n)
            if index not in ROLES:
                continue
            label = ROLES[index]
            t = datetime.strptime(row["date"], "%Y-%m-%d %H:%M")
            assert t.year == y and row["date"] == row["obsDate"]
            at = stamp(t.isoformat()) - H * int(civil)
            if n == 20:
                dur, unit, factor = ("H" if index == "TFB20" else "E"), "CFS", CFS
            else:
                dur, unit, factor = UNITS[n]
            assert row["durCode"] == dur and row["units"].strip() == unit, index
            assert at % 900 == 0
            if not ts[0] <= at <= ts[-1]:
                continue
            key = label, at
            state = tallies[label]
            q = row["value"]
            quality = (row["dataFlag"] or "").strip()
            state["records"] += 1
            if key in seen:
                assert seen[key] == (q, quality)
                state["identical_repeat"] += 1
                continue
            seen[key] = q, quality
            if q is None or q in (-9997, -9998, -9999):
                state["missing"] += 1
                continue
            j = int((at - ts[0]) // 900)
            flags[label][j] = bool(quality)
            allvalues[label][j] = q * factor
            state["flag_" + (quality or "blank")] += 1
    np.testing.assert_array_equal(ts[3::4], times)
    full = {k: v[3::4].copy() for k, v in allvalues.items()}
    quality = {k: v[3::4] for k, v in flags.items()}
    full["low"] = full["barrier"] + full["hatch"]
    full["branch"] = full["low"] + full["outlet"]
    quality["low"] = quality["barrier"] | quality["hatch"]
    quality["branch"] = quality["low"] | quality["outlet"]
    for name, a in full.items():
        if name not in tallies:
            tallies[name] = Counter()
        tallies[name]["hours"] = np.isfinite(a).sum()
        tallies[name]["flagged_hours"] = quality[name].sum()
    return (
        times,
        full,
        quality,
        ts,
        allvalues,
        flags,
        {"rows": dict(tallies), "receipts": receipts},
    )


def report(e):
    a = e[np.isfinite(e)]
    return (
        {
            "n": len(a),
            "rmse": np.sqrt(np.mean(a**2)),
            "mae": np.mean(abs(a)),
            "bias": np.mean(a),
            "p90": np.quantile(abs(a), 0.9),
        }
        if len(a)
        else {"n": 0}
    )


def delay(x, h):
    assert isinstance(h, int)
    q = np.full_like(x, np.nan)
    if h == 0:
        return x.copy()
    if h > 0:
        q[h:] = x[:-h]
    else:
        q[:h] = x[-h:]
    return q


def blocks(t, mask):
    valid = np.flatnonzero(mask)
    return [
        k for k in np.split(valid, np.flatnonzero(np.diff(t[valid]) > H) + 1) if len(k)
    ]
