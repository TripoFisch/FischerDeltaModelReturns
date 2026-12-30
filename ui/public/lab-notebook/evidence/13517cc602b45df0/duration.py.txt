"""Forecast discharge step duration from boundary role or directional continuity."""

from __future__ import annotations

import sys
from dataclasses import replace
from functools import lru_cache

import numpy as np
from arrival_cases import BEYOND, HORIZON, evaluate, package, paired
from finite_boundary import continued, delays, gates, paths, weights
from receipts import compress, save, short
from source_case import source_keys


@lru_cache(maxsize=1)
def release_keys():
    return frozenset(
        s
        for s, meta in source_keys().items()
        if any(role == "release" for _, role, _ in meta["labels"])
    )


def step(q):
    now = q[-6:]
    prev = q[-30:-6]
    if np.isfinite(now).sum() < 5 or np.isfinite(prev).sum() < 18:
        return 0.0
    b = np.nanmedian(prev)
    iqr = np.diff(np.nanpercentile(prev, [25, 75]))[0]
    jump = abs(np.nanmedian(now) - b)
    steady = np.nanmax(now) - np.nanmin(now)
    return float(jump > max(0.05 * abs(b), 2 * iqr) and steady < 0.5 * jump)


def ramp(q):
    q = q[-25:]
    if len(q) < 25 or not np.isfinite(q).all():
        return 0.0
    movement = np.abs(np.diff(q)).sum()
    return float(min(1.0, abs(q[-1] - q[0]) / movement)) if movement > 0 else 0.0


def classify(p, kind):
    if kind == "role":
        return {s: float(s in release_keys()) for s in p.u}
    if kind == "transit":
        return {s: 0.0 for s in p.u}
    rule = {"plateau": step, "ramp": ramp}[kind]
    return {s: rule(q[: p.cutoff + 1]) for s, q in p.u.items()}


def extend(p, finite, persistence):
    u = {}
    if set(p.u) != set(persistence):
        raise ValueError("Missing boundary instruction")
    for k, q in p.u.items():
        p0 = persistence[k]
        if not 0 <= p0 <= 1:
            raise ValueError("Invalid retention")
        j = p.cutoff + 1
        u[k] = np.r_[q[:j], p0 * q[j:] + (1 - p0) * finite.u[k][j:]]
    return replace(p, u=u)


def regime(p):
    clocks = delays(p)
    w, info = weights(p, clocks)
    initial = paths(p, w, clocks)
    x, y = paired(p, initial)
    base = y[-1] - x[-1]
    out = {"hold": package(p, initial, np.full(HORIZON, y[-1]))}
    finite = continued(p, w, clocks, "transit")
    for key in ("transit", "role", "plateau", "ramp"):
        fractions = classify(p, key)
        adjusted = extend(p, finite, fractions)
        arr = paths(adjusted, w, clocks)
        if not np.isclose(arr.a[p.cutoff], x[-1], rtol=1.0e-12, atol=1.0e-12):
            raise ValueError("History changed")
        out[key] = package(
            adjusted,
            arr,
            arr.a[BEYOND:] + base,
            {"persistent_fraction": fractions, **info},
        )
    return out


def classify_effect(result):
    out = {}
    for site, r in result["stats"].items():
        if not r["starts"]:
            continue
        decisions = {}
        for span in ("first", "full"):
            z = r["slices"][span]
            summary = {}
            for key, m in z.items():
                h = z["hold"]["rmse"]
                changes = [
                    row["hold"][span]["rmse"] - row[key][span]["rmse"]
                    for row in result["rows"][site].values()
                    if "missing" not in row and row["hold"][span]["n"]
                ]
                summary[key] = {
                    "median_improvement_m3s": np.median(changes),
                    "gain_pct": 100 * (1 - m["rmse"] / h) if h else None,
                    "sign_over_one_percent": int(m["rmse"] < 0.99 * h)
                    - int(m["rmse"] > 1.01 * h),
                }
            decisions[span] = summary
        out[site] = decisions
    return out


def assess(results):
    results["gate"] = gates(results)
    results["effect"] = classify_effect(results)
    return compress(results)


if __name__ == "__main__":
    out = assess(evaluate(sys.argv[1], regime))
    save(out, sys.argv[2])
    short(out)
    print("pass", [k for k, d in out["gate"].items() if d["pass"]])
    for key in out["gate"]:
        print(
            key,
            [
                (
                    s,
                    out["effect"][s]["first"][key]["sign_over_one_percent"],
                    out["effect"][s]["full"][key]["sign_over_one_percent"],
                )
                for s in out["groups"]["primary"]["full"]["sites"]
            ],
        )
