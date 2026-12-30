"""Retrospective equations on common, measured intervals. No interpolation over gaps."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path
from statistics import mean

import numpy as np
from source_case import (
    HERE,
    HORIZON,
    HOUR,
    PREFIX,
    REGION,
    connect,
    frame,
    geometry,
    issues,
    load_window,
    output,
    source_keys,
)

MODES = {
    "same": (None, 0.0),
    "wave": (1.0, 0.0),
    "slow": (0.5, 0.0),
    "fast": (2.0, 0.0),
    "early": (1.0, -1.0),
    "late": (1.0, 1.0),
}


def receipt():
    r = json.loads((HERE / "support.json").read_bytes())
    if r["network"] != geometry() or r["station_keys"] != source_keys():
        raise ValueError("River locations have changed")
    return r


def lengths(routes):
    # Sum unique measured channel lengths. Count each common tail once.
    legs = {
        "newman_mst": (("merced", "MST"),),
        "vernalis": (("tuolumne", "11290000"), ("stanislaus", "11303000")),
        "whole_san_joaquin": (
            ("tuolumne", "11290000"),
            ("stanislaus", "11303000"),
            ("merced", "MST"),
        ),
        "boyds": (("yuba", "11421000"),),
        "verona": (("feather", "FSB"), ("bear", None)),
        "freeport": (("american", "11446500"),),
    }
    result = {}
    for k, r in routes.items():
        d = next(iter(r["dist_m"].values()))
        for branch, site in legs.get(k, ()):
            path = json.loads((REGION / (branch + ".json")).read_bytes())
            d += path["length_m"] - (path["gauges_m"][site] if site else 0.0)
        result[k] = round(d * 0.001, 4)
    return result


def hourly(q, sub=1):
    return ((q[:-1] + q[1:]) * 0.5).reshape(-1, sub).mean(axis=1)


def shift(q, n):
    if not 0 <= n < len(q):
        raise ValueError("Invalid transit")
    return np.r_[np.full(n, np.nan), q[: len(q) - n]]


def transit(q, delay):
    """Return hour-mean flow and queue inventory in flow-hours at each boundary."""
    if not 0 <= delay < len(q) - 1:
        raise ValueError("Invalid delay")
    n = int(delay)
    f = delay - n
    out = shift(q, n)
    if f:
        out = (1 - f) * out + f * shift(q, n + 1)
    # Calculate queue levels directly by summing all unarrived contributions.
    start = n + int(f > 0.0)
    store = np.full(len(q) + 1, np.nan)
    if start:
        impulses = np.r_[np.ones(n), f] if f else np.ones(n)
        store[start:] = np.convolve(q, impulses, mode="valid")
    else:
        store[:] = 0.0
    return out, store


def travel(length, mode):
    v, j = MODES[mode]
    return 0.0 if v is None else max(0.0, length / (HOUR * v) + j)


def measure(dst, parts, ok):
    n = int(ok.sum())
    if not n:
        return {"hours": 0}
    y = dst[ok]
    x = parts[:, ok]
    residual = y - x.sum(axis=0)
    absolute = abs(x).sum()
    bound = absolute + abs(y).sum()
    gap = float(residual.sum())
    return {
        "hours": n,
        "out_million_m3": y.sum() * HOUR / 1.0e6,
        "in_million_m3": x.sum() * HOUR / 1.0e6,
        "gap_million_m3": gap * HOUR / 1.0e6,
        "gap_m3_s": gap / n,
        "normalized": gap / absolute if absolute else None,
        "mae": np.mean(abs(residual)),
        "rmse": np.sqrt(np.mean(residual**2)),
        "stress_fraction": gap / bound if bound else 0.0,
        "negative_out_hours": int((y < 0).sum()),
    }


def close_budget(same, wave, storage, ok):
    known = ok & np.isfinite(np.diff(storage))
    delta = (same - wave).sum(axis=0)
    estimate = np.diff(storage)
    scale = max(1.0, np.sum(abs(same[:, known])) + np.sum(abs(wave[:, known])))
    error = np.sum(abs(delta[known] - estimate[known])) / scale
    if error > 1.0e-9:
        raise ValueError("Unaccounted water")
    return {
        "all_dS_Mm3": delta[ok].sum() * HOUR / 1.0e6,
        "observed_queue_hours": int(known.sum()),
        "known_dS_Mm3": estimate[known].sum() * HOUR / 1.0e6,
        "relative_error": error,
    }


def route_budget(route, raw, fine):
    ds = route["dist_m"]
    target = raw[route["target"]]
    parts = {}
    volumes = {}
    for mode in MODES:
        result = [transit(raw[s], travel(m, mode)) for s, m in ds.items()]
        parts[mode] = np.array([x for x, _ in result])
        volumes[mode] = np.sum([v for _, v in result], axis=0)
    available = np.isfinite(target)
    for matrix in parts.values():
        available &= np.isfinite(matrix).all(axis=0)
    available[:PREFIX] = False
    main = {k: measure(target, p, available) for k, p in parts.items()}
    budgets = {
        k: close_budget(parts["same"], p, volumes[k], available)
        for k, p in parts.items()
    }
    weeks = []
    for w in range(2):
        idx = np.arange(len(target)) - PREFIX
        ok = available & (idx // 168 == w)
        weeks.append({k: measure(target, parts[k], ok) for k in ("same", "wave")})
    fine_out = fine[route["target"]]
    dense = np.array([fine[s] for s in ds])
    mask = available & np.isfinite(fine_out) & np.isfinite(dense).all(axis=0)
    sensitivity = {
        "hour": measure(target, parts["same"], mask),
        "quarter": measure(fine_out, dense, mask),
    }
    return {
        "modes": main,
        "weeks": weeks,
        "volume": budgets,
        "clock_check": sensitivity,
    }


def tally(rows, length):
    valid = [r for r in rows if r["modes"]["same"]["hours"] >= 0.75 * HORIZON]
    if not valid:
        return {"starts": 0}
    by_mode = {}
    for mode in MODES:
        a = [r["modes"][mode] for r in valid]
        by_mode[mode] = {k: mean(z[k] for z in a) for k in ("gap_m3_s", "rmse", "mae")}
        by_mode[mode].update(
            total_gap_Mm3=sum(z["gap_million_m3"] for z in a),
            equivalent_gap_m3_s_per_km=by_mode[mode]["gap_m3_s"] / length,
        )
    stress = np.array(
        [[r["modes"][m]["stress_fraction"] for m in MODES] for r in valid]
    )
    scores = {
        "starts": len(valid),
        "length_km": length,
        "hours": sum(r["modes"]["wave"]["hours"] for r in valid),
        "averages": by_mode,
    }
    for threshold in (5, 10):
        short = int((stress.max(axis=1) < -threshold / 100.0).sum())
        gain = int((stress.min(axis=1) > threshold / 100.0).sum())
        scores[str(threshold)] = {
            "short": short,
            "gain": gain,
            "persistent": max(short, gain) >= 5 and min(short, gain) == 0,
        }
    return scores


def evaluate(path):
    meta = receipt()
    routes = {k: r for k, r in meta["network"]["routes"].items() if meta["eligible"][k]}
    distances = lengths(routes)
    detail = {}
    with closing(connect(path)) as db:
        for d, t in issues().items():
            panel = load_window(db, d, receipt=meta)
            coarse = {s: hourly(w) for s, w in frame(panel, t).items()}
            fine = {s: hourly(w, 4) for s, w in frame(panel, t, 900).items()}
            detail[d] = {k: route_budget(r, coarse, fine) for k, r in routes.items()}
    summary = {k: tally([a[k] for a in detail.values()], distances[k]) for k in routes}
    return {"summary": summary, "per_start": detail}


if __name__ == "__main__":
    data = evaluate(Path(sys.argv[1]))
    output(data, sys.argv[2])
    for k, s in data["summary"].items():
        baseline = s["averages"]["same"]
        lagged = s["averages"]["wave"]
        print(
            k,
            s["starts"],
            s["hours"],
            round(baseline["gap_m3_s"], 2),
            round(lagged["gap_m3_s"], 2),
            round(baseline["rmse"], 2),
            round(lagged["rmse"], 2),
            s["5"],
            s["10"],
        )
