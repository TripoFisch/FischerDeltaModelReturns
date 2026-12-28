"""November consistency of measured flow, stage and a prior release."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "bay_clock_20261227"
H = 3600


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc(t):
    return dt.datetime.fromtimestamp(t, dt.UTC).isoformat()


def summary(x):
    return {
        "n": len(x),
        "range": [float(min(x)), float(max(x))],
        "mean": float(np.mean(x)),
        "rms": float(np.mean(np.square(x)) ** 0.5),
    } if len(x) else {"n": 0}


def evaluate():
    data = {"THA": {}, "GRL": {}}
    with (BASE / "history.csv").open() as f:
        for r in csv.DictReader(f):
            if r["period"] == "november" and r["site"] in data:
                assert r["unit"] == "m3/s"
                t = int(r["time"])
                assert t not in data[r["site"]]
                data[r["site"]][t] = float(r["value"])
    with (HERE / "stage.csv").open() as f:
        stage = {int(r["time"]): float(r["stage_m"]) for r in csv.DictReader(f)}
    q, release = data["GRL"], data["THA"]
    pair = sorted(stage.keys() & q.keys())
    times = [t for t in pair if t - 3 * H in release]
    low = {t for t in times if 0 <= q[t] < release[t - 3 * H] / 2}
    control = sorted(set(times) - low)
    groups = []
    for t in sorted(low):
        if not groups or t - groups[-1][-1] != H:
            groups.append([])
        groups[-1].append(t)
    by_stage = {}
    for t in pair:
        by_stage.setdefault(stage[t], []).append(q[t])
    out = {
        "sha256": {p.name: digest(p) for p in [
            Path(__file__), HERE / "stage_source.py", HERE / "stage.csv",
            BASE / "history.csv", BASE / "history-source.json"]},
        "counts": [len(stage), len(q), len(release), len(pair), len(times)],
        "correlation": float(np.corrcoef([stage[t] for t in pair], [q[t] for t in pair])[0, 1]),
        "stage_bins": len(by_stage),
        "repeated_bins": sum(len(v) > 1 for v in by_stage.values()),
        "worst_same_stage_span": max(max(v) - min(v) for v in by_stage.values()),
        "events": [],
    }
    for name, sample in [("all", times), ("low", sorted(low)), ("other", control)]:
        out[name] = {
            "measured": summary([q[t] for t in sample]),
            "stage": summary([stage[t] for t in sample]),
            "release": summary([release[t-3*H] for t in sample]),
            "lagged_minus_measured": summary([release[t-3*H]-q[t] for t in sample]),
            "hourly_change": summary([q[t]-q[t-H] for t in sample if t-H in q]),
            "three_hour_hold_error": summary([q[t]-q[t+3*H] for t in sample if t+3*H in q]),
        }
    for group in groups:
        first, last = group[0], group[-1]
        out["events"].append({
            "first": utc(first), "last": utc(last), "samples": len(group),
            "rows_time_q_stage_prior_release": [
                [utc(t), q.get(t), stage.get(t), release.get(t-3*H)]
                for t in range(first - H, last + 4*H, H)
            ],
        })
    return out


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
