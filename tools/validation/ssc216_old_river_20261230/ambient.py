"""Measure concurrently missing records and hour-long changes at optical onsets."""

import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

import analyze
import anchor
import numpy as np
import replay
from availability import FLOWS
from river_events import event


def thermometer(db, site, clock):
    rows = analyze.archived(db, site, "water_temperature", clock)
    values = np.full(len(clock), np.nan)
    status = Counter()
    for t, v, f, u in rows:
        if t % 900:
            status["off_clock"] += 1
        elif u != "degC":
            status["unit"] += 1
        elif (f or "").strip():
            status["flag"] += 1
        elif v is None or not 0.5 <= v <= 35:
            status["invalid"] += 1
        else:
            ix = (t - int(clock[0])) // 900
            if np.isfinite(values[ix]):
                raise ValueError("Duplicate temperature")
            values[ix] = v
    status["kept"] = int(np.isfinite(values).sum())
    status["missing_or_rejected"] = len(clock) - status["kept"]
    return values, status


def missing_kind(rows, clock, site):
    seen = np.full(len(clock), "absent", dtype=object)
    for t, v, flag, unit in analyze.unpack(rows, site, 20):
        if t % 900 or t < clock[0] or t > clock[-1]:
            continue
        i = (t - int(clock[0])) // 900
        if unit != "m3/s":
            reason = "unit"
        elif v is None or not np.isfinite(v):
            reason = "missing_value"
        elif (flag or "").strip():
            reason = "qualified"
        else:
            reason = "usable"
        if seen[i] != "usable":
            seen[i] = reason
    return seen


def difference(x):
    values = np.full(len(x), np.nan)
    valid = np.isfinite(x)
    windows = np.convolve(valid.astype(int), np.ones(5), "valid") == 5
    ix = np.flatnonzero(windows) + 4
    values[ix] = x[ix] - x[ix - 4]
    return values


def compare(temp, t, d):
    changes = difference(temp)
    if not np.isfinite(changes[t]):
        return {"observed": False}
    ix = t + np.array([-3, -2, -1, 1, 2, 3]) * d
    ix = ix[(ix >= 0) & (ix < len(changes))]
    ref = abs(changes[ix])
    ref = ref[np.isfinite(ref)]
    complete = t + 4 < len(temp) and np.isfinite(temp[t : t + 5]).all()
    out = {
        "observed": True,
        "next_complete": bool(complete),
        "delta_C": changes[t],
        "controls": len(ref),
    }
    if len(ref) >= 2:
        med = np.median(ref)
        out.update(reference_abs_C=med, strong=bool(abs(changes[t]) > 2 * med))
    return out


def summarize(episodes, site):
    matched = [
        a[site] for a in episodes if all("strong" in i for i in a[site].values())
    ]
    strong = sum(all(z["strong"] for z in row.values()) for row in matched)
    complete = sum(row["solar"]["next_complete"] for row in matched)
    return {
        "matched": len(matched),
        "both_clocks": strong,
        "maintained": complete,
        "passes": len(matched) >= 3
        and strong * 3 >= 2 * len(matched)
        and complete * 2 >= len(matched),
    }


def episode(site, rows, clock, temps):
    values, _ = analyze.screen(analyze.unpack(rows, site, 221), clock, "FNU")
    flow, _ = analyze.screen(analyze.unpack(rows, site, 20), clock, "m3/s")
    reason = missing_kind(rows, clock, site)[100:]
    np.testing.assert_array_equal(reason == "usable", np.isfinite(flow[100:]))
    labels = event(values[100:], 6)[0]
    temperature = temps[site][100:]
    coverage = {}
    for name, ix in (
        ("ordinary", labels == 0),
        ("high", labels > 0),
        ("sustained", labels == 4),
        ("high_no_flow", (labels > 0) & ~np.isfinite(flow[100:])),
        ("optical_missing", labels < 0),
    ):
        coverage[name] = {
            "n": int(ix.sum()),
            "flow": dict(Counter(reason[ix].tolist())),
            "temperature": int(np.isfinite(temperature[ix]).sum()),
        }
    candidates = np.flatnonzero((labels == 4) & np.r_[True, labels[:-1] != 4])
    onset = [int(t) for t in candidates if t and labels[t - 1] == 0]
    records = [
        {
            s: {
                k: compare(temp, t + 100, step)
                for k, step in (("solar", 96), ("tidal", 100))
            }
            for s, temp in temps.items()
        }
        for t in onset
    ]
    return {
        "coverage": coverage,
        "sustained": len(candidates),
        "documented_start": len(onset),
        "joint_summary": summarize(records, site),
        "episodes": records,
    }


def run(web, backfill):
    if replay.digest(backfill) != analyze.ARCHIVE:
        raise ValueError("Changed backfill")
    ref = json.loads(replay.REFERENCE.read_bytes())
    data = {}
    with closing(
        sqlite3.connect(backfill.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        for d in replay.DATES:
            config = ref["inputs"][d]
            clock = np.arange(config["issue"] - 99 * 900, config["last"] + 1, 900)
            rows = anchor.mud.archive(web, d, ref)
            temp = {}
            supports = {}
            for site in FLOWS:
                temp[site], supports[site] = thermometer(db, site, clock)
            data[d] = {
                s: {"support": supports[s], **episode(s, rows, clock, temp)}
                for s in FLOWS
            }
    return {
        "verification_hash": analyze.ARCHIVE,
        "details": data,
        "recurrent": {
            s: sum(x[s]["joint_summary"]["passes"] for x in data.values()) >= 2
            for s in FLOWS
        },
    }


if __name__ == "__main__":
    r = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(r, allow_nan=False, indent=2) + "\n")
    for d, info in r["details"].items():
        v = info["OH4"]
        print(d, v["support"], v["coverage"], v["joint_summary"])
