"""Place independent gauge locations on the measured river path. Never change the path."""

from __future__ import annotations

import json
import sys
import tomllib
from contextlib import closing
from pathlib import Path

import numpy as np
from ledger_cases import close_budget, hourly, measure, receipt, transit, travel
from pyproj import Transformer
from source_case import (
    HORIZON,
    PREFIX,
    REGION,
    connect,
    frame,
    issues,
    load_window,
    output,
)

CASES = ("wave", "fast", "slow", "early", "late")
STATE = {"OBB": (-120.7500, 37.7830), "RIP": (-121.1090, 37.7300)}


def project(xy, arc, point):
    """Interpolate the original mapped distance, not a projected arc length."""
    steps = np.diff(xy, axis=0)
    length2 = np.sum(steps**2, axis=1)
    ids = np.flatnonzero(length2 > 0.0)
    if len(ids) == 0 or len(xy) != len(arc) or np.any(np.diff(arc) < 0.0):
        raise ValueError("Invalid chainage")
    t = np.clip(np.sum((point - xy[ids]) * steps[ids], axis=1) / length2[ids], 0.0, 1.0)
    offsets = np.linalg.norm(xy[ids] + t[:, None] * steps[ids] - point, axis=1)
    chain = arc[ids] + t * np.diff(arc)[ids]
    at = int(np.argmin(offsets))
    options = np.where(abs(chain - chain[at]) >= 500.0, offsets, np.inf)
    other = int(np.argmin(options))
    edge = bool(chain[at] == arc[0] or chain[at] == arc[-1])
    return {
        "arc_m": round(float(chain[at]), 2),
        "offset_m": round(float(offsets[at]), 2),
        "clipped": edge,
        "clear": not edge and offsets[at] <= 500,
        "next_segment_500m_or_more": None
        if not np.isfinite(options[other])
        else {
            "arc_m": round(float(chain[other]), 2),
            "offset_m": round(float(options[other]), 2),
        },
        "end_distance_m": round(float(np.linalg.norm(xy[-1] - point)), 2),
    }


def positions():
    transform = Transformer.from_crs(4326, 32610, always_xy=True)
    stations = tomllib.loads((REGION / "flood_stages.toml").read_text())["gauges"]
    sites = dict(STATE)
    for row in stations:
        if row["id"] in ("OBBC1", "RIPC1", "VNSC1"):
            if row["source"] != "nwps" or row["read"] != "2026-11-29":
                raise ValueError("Unrecognized metadata")
            sites[row["id"]] = (row["lon"], row["lat"])
    mapped = {}
    for k, coords in sites.items():
        river = "san_joaquin" if k == "VNSC1" else "stanislaus"
        line = json.loads((REGION / (river + ".json")).read_bytes())
        xy = np.column_stack(transform.transform(*np.array(line["coords"]).T))
        pt = np.array(transform.transform(*coords))
        mapped[k] = {"point": coords, **project(xy, np.array(line["chainage_m"]), pt)}
        last = "11303500" if river == "san_joaquin" else "11303000"
        mapped[k]["to_target_m"] = round(line["gauges_m"][last] - mapped[k]["arc_m"], 2)
    return mapped


def lag_change(target, expected, mask, h):
    good = mask[h:] & mask[:-h]
    error = target - expected
    diff = (error[h:] - error[:-h])[good]
    return {
        "hours": len(diff),
        "ss": diff @ diff,
        "rmse": None if len(diff) == 0 else np.sqrt(np.mean(diff**2)),
    }


def compare(x, y, distances):
    raw = {
        (k, m): transit(x, travel(d, m)) for k, d in distances.items() for m in CASES
    }
    valid = np.isfinite(x) & np.isfinite(y)
    valid[:PREFIX] = False
    for q, _ in raw.values():
        valid &= np.isfinite(q)
    if not valid.any():
        return {"hours": 0}
    outputs = {k: {} for k in distances}
    for (k, m), (q, S) in raw.items():
        point = measure(y, q[None, :], valid)
        err = y[valid] - q[valid]
        outputs[k][m] = {
            "ss": err @ err,
            "rmse": point["rmse"],
            "gap": point["gap_m3_s"],
            "stress": point["stress_fraction"],
            "short_5pct": point["stress_fraction"] < -0.05,
            "hour": lag_change(y, q, valid, 1),
            "day": lag_change(y, q, valid, 24),
            "inventory": close_budget(x[None, :], q[None, :], S, valid),
        }
    return {
        "hours": int(valid.sum()),
        "missing": int(HORIZON - valid.sum()),
        "cases": outputs,
    }


def summarize(start, key, mode):
    selected = [v for v in start.values() if v["hours"] >= 252]
    a = [v["cases"][key][mode] for v in selected]
    b = [v["cases"]["release"][mode] for v in selected]

    def pooled(w):
        return np.sqrt(sum(o[w]["ss"] for o in a) / sum(o[w]["hours"] for o in a))

    return {
        "starts": len(a),
        "pooled_rmse": np.sqrt(
            sum(o["ss"] for o in a) / sum(v["hours"] for v in selected)
        ),
        "mean_gap": np.mean([o["gap"] for o in a]),
        "mean_absolute_gap": np.mean([abs(o["gap"]) for o in a]),
        "hour_change": pooled("hour"),
        "day_change": pooled("day"),
        "stress_deficit": sum(o["short_5pct"] for o in a),
        "gap_improved": sum(
            abs(o["gap"]) < abs(u["gap"]) for o, u in zip(a, b, strict=True)
        ),
        "hour_improved": sum(
            o["hour"]["rmse"] < u["hour"]["rmse"] for o, u in zip(a, b, strict=True)
        ),
        "day_improved": sum(
            o["day"]["rmse"] < u["day"]["rmse"] for o, u in zip(a, b, strict=True)
        ),
        "joint_improved": sum(
            o["hour"]["rmse"] < u["hour"]["rmse"] and abs(o["gap"]) < abs(u["gap"])
            for o, u in zip(a, b, strict=True)
        ),
    }


def evaluate(path):
    sites = positions()
    meta = receipt()
    lengths = {
        "release": meta["network"]["routes"]["ripon"]["dist_m"]["OBB"],
        "weather": sites["OBBC1"]["to_target_m"],
        "state": sites["OBB"]["to_target_m"],
    }
    runs = {}
    with closing(connect(path)) as db:
        for d, t in issues().items():
            q = frame(load_window(db, d, receipt=meta), t)
            runs[d] = compare(hourly(q["OBB"]), hourly(q["11303000"]), lengths)
    pooled = {k: {m: summarize(runs, k, m) for m in CASES} for k in lengths}
    return {"sites": sites, "distance_m": lengths, "cases": runs, "summary": pooled}


if __name__ == "__main__":
    evidence = evaluate(Path(sys.argv[1]))
    output(evidence, sys.argv[2])
    print(evidence["sites"], evidence["distance_m"])
    for k, summary in evidence["summary"].items():
        for m, r in summary.items():
            print(k, m, *[round(float(v), 6) for v in r.values()])
    print({d: r["hours"] for d, r in evidence["cases"].items()})
