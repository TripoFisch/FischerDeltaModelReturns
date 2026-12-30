"""Estimate sediment arriving from the sea using pre-issue inputs and modeled water.

The USGS continuous concentration estimates after issue are reserved exclusively
for evaluation of the already constructed boundary series.
"""
import csv
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from check import ORIGIN, DAY, END, SNAPSHOT, sha, score
from finite import inputs, summarize, oq


TRIALS = ("load", "repeat", "phase", "anomaly")


def net_influx(g, w, node):
    """Recover the signed inflow for a pure stage boundary only."""
    n = g.net
    if (any(k == node for _, k in n.openings) or np.any(g.qext_at[~g.qext_pool] == node)
            or any(np.any(b.bank_node == node) for b in n.basins)):
        raise ValueError("boundary also has external connections")
    return w.flow[:, n.up == node, 0].sum(axis=1) - w.flow[:, n.down == node, 1].sum(axis=1)


def construct(before, flow, step):
    """Concentration input ends at issue. Flow is known on every modeled step."""
    if 3600 % step:
        raise ValueError("require integer steps per hour")
    hour = int(3600 / step)
    period = 25 * hour
    stop = len(before)
    if stop < 7 * DAY // step + 1 or not np.isfinite(before).all():
        raise ValueError("short or missing setup")
    future = np.arange(stop, len(flow))
    past = np.arange(stop - period, stop)
    weights = np.maximum(flow[past], 0.)
    if weights.sum() <= 0.:
        raise ValueError("no incoming water in hold window")
    states = np.column_stack([flow, np.r_[np.zeros(hour), flow[hour:]-flow[:-hour]]])
    # When setup is exactly seven days, the first hour lacks a lag.
    # Keep only states with a complete one-hour change.
    use = np.arange(max(hour, stop - 168*hour), stop)
    scale = np.std(states[use], axis=0)
    if not np.isfinite(scale).all() or min(scale) <= 0:
        raise ValueError("unresolved phase")
    sums = np.r_[0., np.cumsum(before)]
    means = (sums[use + 1] - sums[np.maximum(0, use + 1 - period)]) / np.minimum(period, use + 1)
    result = dict(load=np.full(len(future), np.average(before[past], weights=weights)),
                  repeat=np.resize(before[past], len(future)), last=np.full(len(future), before[-1]))
    for name in ("phase", "phase12", "phase50", "anomaly"):
        result[name] = np.empty(len(future))
    for j, i in enumerate(future):
        d2 = np.sum(((states[use] - states[i]) / scale) ** 2, axis=1)
        order = np.argsort(d2, kind="stable")[:50]
        for k, name in ((12, "phase12"), (25, "phase"), (50, "phase50")):
            result[name][j] = np.mean(before[use[order[:k]]])
        # The daily level of the pre-issue history is removed at each analogue.
        result["anomaly"][j] = np.mean(before[past]) + np.mean((before[use] - means)[order[:25]])
    return result


def forecast(directory, folder):
    g, w, times, geometry, (src, initial, bed), _ = inputs(directory, folder)
    node, = src.boundary
    flow = net_influx(g, w, node)
    clock = oq.clock_of(g, w)
    stop = np.searchsorted(clock, ORIGIN, side="right")
    if clock[stop-1] != ORIGIN or clock[-1] != END:
        raise ValueError("incorrect clock")
    values = src.boundary[node]
    trials = construct(values[:stop], flow, g.dt)
    trials["control"] = values[stop:].copy()
    return (g, w, times, geometry, (src, initial, bed), node, stop,
            clock[stop:], flow[stop:], trials)


def observed(snapshot):
    if sha(snapshot) != SNAPSHOT:
        raise ValueError("wrong archive")
    db = sqlite3.connect(snapshot.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    readings = {}
    for depth in ("upper", "lower"):
        rows = db.execute(
            """SELECT o.t,o.value FROM obs o JOIN series s ON o.series_id=s.id
               WHERE s.source='usgs' AND s.site='11455780' AND s.parameter=? AND s.unit='mg/L'
               AND o.t > ? AND o.t <= ? ORDER BY o.t""",
            ("suspended_sediment_" + depth, ORIGIN, END))
        readings[depth] = {t: x for t, x in rows if x is not None and np.isfinite(x) and x >= 0}
    db.close()
    return readings


def check(trials, t, q, snapshot):
    readings = observed(snapshot)
    use = np.array([i for i, target in enumerate(t)
                    if target in readings["upper"] and target in readings["lower"]])
    a, b = (np.array([readings[name][t[i]] for i in use]) for name in ("upper", "lower"))
    targets = {"upper": a, "lower": b, "mean": (a+b) / 2}
    out = dict(mean_abs_depth_difference=float(np.mean(abs(a-b))),
               min_forecast={k: float(v.min()) for k, v in trials.items()})
    for part, sel in (("all", np.ones(len(use), bool)), ("entering", q[use] > 0), ("leaving", q[use] < 0)):
        out[part] = dict(n=int(sel.sum()), mean=float(targets["mean"][sel].mean()),
                         scores={name: {k: score(v[use[sel]], actual[sel]) for k, v in trials.items()
                                        if min(v) >= 0} for name, actual in targets.items()})
    print("influx", out["entering"]["n"], {k: v["rmse"] for k, v in out["entering"]["scores"]["mean"].items()})
    return out


def run(method, directory, folder, snapshot, out):
    g, w, times, geometry, prepared, n, stop, t, q, trials = forecast(directory, folder)
    if method == "boundary":
        result = check(trials, t, q, snapshot)
    elif method in TRIALS:
        forcing = trials[method]
        if not np.isfinite(forcing).all() or np.any(forcing < 0):
            result = dict(rejected="invalid concentration")
        else:
            prepared[0].boundary[n][stop:] = forcing
            layer, budget = oq.carry("ssc", g, w, times, geometry, prepared, first=1)
            with (out / "pairs.csv").open() as f:
                cols = sorted({int(r["column"]) for r in csv.DictReader(f)})
            candidate = {(int(time), c): float(layer.channels[i, c]) for i, time in enumerate(times) for c in cols}
            sites, overview = summarize(out / "pairs.csv", candidate)
            result = dict(method=method, budget=budget, sites=sites, aggregate=overview)
            print(method, overview["full"]["trial"], overview["later"]["trial"])
    else:
        raise ValueError("unknown trial")
    (out / ("ocean-" + method + ".json")).write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
