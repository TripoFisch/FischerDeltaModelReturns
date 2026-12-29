"""Read measured discharge without inventing missing values or shifting raw timestamps."""

import gzip
import hashlib
import json
import sys
from collections import Counter
from datetime import UTC, datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

import numpy as np

from gridley_issued import groups
from gridley_sources import (
    CACHE,
    CFS,
    DATES,
    PREVIOUS,
    THERMAL,
    YEARS,
    H,
    digest,
    read,
    save,
)

REGION = ZoneInfo("America/Los_Angeles")
KEYS = ("THA85", "GRL20", "GRL1", "FSB20", "ORO15")
SENSORS = {
    1: ("FEET", 0.3048),
    20: ("CFS", CFS),
    85: ("CFS", CFS),
    15: ("AF", 1233.48183754752),
}
SAMPLES = {"THA85": "H", "GRL20": "E", "GRL1": "E", "FSB20": "E", "ORO15": "H"}


def windows(group):
    if group == "winter":
        return "2026-01-22", "2026-03-30"
    assert int(group) in YEARS
    return group + "-05-19", group + "-08-19"


def stamp(text, civil=False):
    t = datetime.strptime(text, "%Y-%m-%d %H:%M" if " " in text else "%Y-%m-%d")
    if civil:
        local = t.replace(tzinfo=REGION)
        if datetime.fromtimestamp(local.timestamp(), REGION).replace(tzinfo=None) != t:
            return None
        return int(local.timestamp())
    return int(t.replace(tzinfo=UTC).timestamp()) + 8 * H


def previous(group):
    assert int(group) in YEARS
    records = read("source-" + group, THERMAL)["receipts"]
    for k, v in records.items():
        if not any(marker in k for marker in ("-THA-85", "-GRL-20", "-SHA-15")):
            continue
        if k[:10] > windows(group)[1]:
            continue
        p = PREVIOUS / (k + ".json.gz")
        content = gzip.decompress(p.read_bytes())
        assert hashlib.sha256(content).hexdigest() == v["sha256"]
        yield k, json.loads(content)


def inputs(group):
    if group != "winter":
        yield from previous(group)
    if group in DATES:
        for key, row in read("water-" + group).items():
            p = CACHE / row["path"]
            assert digest(p) == row["sha256"]
            if row["status"] == 200:
                yield key, json.loads(p.read_bytes())


@lru_cache
def readings(group, civil=False):
    first, last = windows(group)
    start = stamp(first)
    stop = stamp(last)
    grid = np.arange(start, stop, H // 4)
    size = len(grid)
    q = {k: np.full(size, np.nan) for k in KEYS}
    flag = {k: np.zeros(size, bool) for k in KEYS}
    available = {k: np.zeros(size, int) for k in KEYS}
    audit = {k: Counter() for k in KEYS}
    seen = set()
    for _name, rows in inputs(group):
        for v in rows:
            n = int(v["SENSOR_NUM"])
            key = v["stationId"] + str(n)
            if key not in KEYS:
                continue
            unit, scale = SENSORS[n]
            assert v["durCode"] == SAMPLES[key] and v["units"].strip() == unit
            t, u = stamp(v["date"], civil), stamp(v["obsDate"], civil)
            log = audit[key]
            if t is None or u is None:
                log["nonexistent_hour"] += 1
                continue
            if not start <= t < stop:
                continue
            assert t % (H // 4) == 0
            j = (t - start) // (H // 4)
            assert t == grid[j]
            log["n"] += 1
            log["obs_minus_time_s_" + str(u - t)] += 1
            f = (v["dataFlag"] or "").strip()
            log["flag_" + (f or "empty")] += 1
            value = v["value"]
            if value in (None, -9999, -9998, -9997) or (n != 1 and value < 0):
                log["invalid"] += 1
                continue
            val = value * scale
            if (key, j) in seen:
                log["duplicate"] += 1
                if not np.isclose(val, q[key][j]):
                    q[key][j] = np.nan
                    log["conflict"] += 1
                    continue
            seen.add((key, j))
            q[key][j] = val
            flag[key][j] |= bool(f)
            available[key][j] = max(t, u, available[key][j])
    for key in KEYS:
        valid = np.isfinite(q[key])
        audit[key].update(
            valid=valid.sum(),
            full_hours=valid[::4].sum(),
            flagged=(valid & flag[key]).sum(),
        )
    if not civil and group != "winter":
        with np.load(THERMAL / ("water-" + group + ".npz"), allow_pickle=False) as p:
            j = np.searchsorted(p["hours"], grid[::4])
            assert np.array_equal(p["hours"][j], grid[::4])
            for k in ("THA85", "GRL20", "ORO15"):
                np.testing.assert_allclose(
                    p[k][j], q[k][::4], atol=0.0001, rtol=0, equal_nan=True
                )
    return grid, q, flag, available, audit


def compare(q, d):
    valid = np.isfinite(q) & np.isfinite(d)
    if valid.sum() < 10:
        return None
    a, b = q[valid], d[valid]
    return {
        "n": int(valid.sum()),
        "r": np.corrcoef(a, b)[0, 1] if a.std() * b.std() > 0 else None,
        "rmse": np.sqrt(np.mean((a - b) ** 2)),
    }


def departures(grid, values):
    river = values["GRL20"][::4]
    level = values["GRL1"][::4]
    lower = values["FSB20"][::4]
    release = values["THA85"][::4]
    exact = grid[::4]
    a = values["GRL20"].reshape(-1, 4)
    qdiff = np.diff(river)
    hdiff = np.diff(level)
    # Compare a sharp, short fall against the starting value and recovery.
    hits = []
    for i in range(4, len(river) - 4):
        now = river[i]
        prev = river[i - 1]
        if not (prev > now + 10 and now < 0.75 * prev):
            continue
        if not np.any(river[i + 1 : i + 4] > 0.9 * prev):
            continue
        upstream = release[i - 4 : i - 2]
        moving = lower[i : i + 4]
        hits.append(
            {
                "time": int(exact[i]),
                "flow": list_or_none(river[i - 1 : i + 4]),
                "stage": list_or_none(level[i - 1 : i + 4]),
                "upstream": list_or_none(upstream),
                "lower": list_or_none(moving),
            }
        )
    return {
        "extreme_drop_recovery": hits,
        "flow_stage_corr": corr(river, level),
        "changes": corr(qdiff, hdiff),
        "same_flow": int((qdiff == 0).sum()),
        "same_level": int((hdiff == 0).sum()),
        "hour_to_following_quarters": compare(river, a.mean(1)),
        "release_lags_h_2_3_4": [compare(river[j:], release[:-j]) for j in (2, 3, 4)],
        "lower_lags_h_6_12_18_24": [
            compare(lower[j:], river[:-j]) for j in (6, 12, 18, 24)
        ],
    }


def corr(a, b):
    d = compare(a, b)
    return {"n": d["n"], "r": d["r"]} if d else None


def list_or_none(v):
    return [float(x) if np.isfinite(x) else None for x in v]


def build(group):
    main, q, _, _, audit = readings(group)
    alt, other, _, _, test = readings(group, True)
    out = {
        "first": main[0],
        "last": main[-1],
        "standard": audit,
        "civil": test,
        "differences": departures(main, q),
        "civil_differences": departures(alt, other),
    }
    save("gauge-" + group, out)
    print(
        group,
        [audit[k]["full_hours"] for k in KEYS],
        out["differences"]["flow_stage_corr"],
        len(out["differences"]["extreme_drop_recovery"]),
    )


if __name__ == "__main__":
    if sys.argv[1] == "open":
        for group in ("2021", "2022"):
            build(group)
    for group in groups(sys.argv[1]):
        build(group)
