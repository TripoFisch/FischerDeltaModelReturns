"""Independent upstream context for a receiving station with no local history."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from context_flow import SPEEDS, recent
from excursion_check import SITE, T
from frontier import panels
from ledger_cases import receipt
from receipts import save
from source_case import epoch
from warning_clock import LATENCIES, choose, merge

NETWORK = (
    Path(__file__).resolve().parents[1] / "budget216_context_20261230" / "results.json"
)
RULES = ("twice", "fourfold", "branches")


def upper_limits(flow):
    """Rows by feeder, clock and update. No receiver history enters these bounds."""
    sums = flow.sum(axis=0)
    complete = np.isfinite(sums)
    valid = complete.all(axis=0) & np.all(sums >= 0, axis=0)
    high = np.max(sums, axis=0)
    separate = np.max(flow, axis=1).sum(axis=0)
    return (
        complete,
        valid,
        {
            "twice": 2 * high + 5.0,
            "fourfold": 4 * high + 5.0,
            "branches": 4 * separate + 5.0,
        },
    )


def arrival(feed, route, delay, stamp, cutoff):
    rows = []
    for station, metres in route["dist_m"].items():
        p = feed[station]
        ready = p.ready(delay)
        rows.append(
            np.stack(
                [
                    recent(p, ready, stamp - int(np.ceil(metres / v)), cutoff)
                    for v in SPEEDS
                ]
            )
        )
    return np.stack(rows)


def audit(feed, r, delay):
    p = feed[r["target"]]
    d = choose(p, delay)
    z = d.front
    t = p.stamp(z.index)
    upstream = arrival(feed, r, delay, t, z.receipt)
    complete, valid, thresholds = upper_limits(upstream)
    support = complete.sum(axis=0)
    test = (d.value > 0) & (9 * d.value >= 5)
    cold = ~d.history
    row = {
        "n": len(test),
        "full": int(valid.sum()),
        "partial": int(np.sum((support > 0) & (support < 3))),
        "none": int(np.sum(support == 0)),
        "negative": int(np.sum((support == 3) & ~valid)),
        "cold": int(cold.sum()),
        "cold_supported": int(np.sum(cold & valid)),
        "challenge": int(test.sum()),
        "possible": int(np.sum(test & valid)),
    }
    for k, b in thresholds.items():
        normal = valid & (d.value > b)
        injected = test & valid & (10 * d.value > b)
        row[k] = {
            "ordinary": int(normal.sum()),
            "challenge": int(injected.sum()),
            "new": int((injected & ~normal).sum()),
            "warning_no_history": int(np.sum(normal & cold)),
        }
    event = None
    if p.site == SITE and p.day == "11-19":
        idx = np.flatnonzero(t == T)
        if len(idx) != 1:
            raise ValueError("Missing exceptional clock")
        i = int(idx[0])
        event = {
            "observed": epoch(int(t[i])),
            "available": epoch(int(z.receipt[i])),
            "cold": bool(cold[i]),
            "supported": bool(valid[i]),
            "support_by_speed": np.isfinite(upstream[:, :, i]).sum(axis=0).tolist(),
            "branches": len(r["dist_m"]),
            "incoming": [
                u if np.isfinite(u) else None for u in upstream[:, :, i].sum(axis=0)
            ],
            "warning": {
                k: bool(valid[i] and d.value[i] > b[i]) for k, b in thresholds.items()
            },
        }
    return row, event


def study(path):
    order = json.loads(NETWORK.read_bytes())["primary"]
    routes = receipt()["network"]["routes"]
    bank = {}
    for p in panels(path):
        if p.family != "bypass":
            bank.setdefault(p.day, {})[p.site] = p
    out = {}
    for c, delay in LATENCIES.items():
        by = {}
        found = []
        for key, route in order.items():
            rows = []
            for feed in bank.values():
                row, event = audit(feed, routes[route], delay)
                rows.append(row)
                if event:
                    found.append(event)
            by[key] = merge(rows)
        if len(found) != 1:
            raise ArithmeticError("Critical case count")
        totals = merge(list(by.values()))
        if totals["n"] != sum(
            totals[k] for k in ("full", "partial", "none", "negative")
        ):
            raise ValueError("Coverage")
        out[c] = {"stations": by, "event": found[0], "all": totals}
    tests = {}
    for k in RULES:
        heavy = []
        misses = []
        for c, r in out.items():
            for site, u in r["stations"].items():
                if u["n"] >= 100 and u[k]["ordinary"] > 0.01 * u["n"]:
                    heavy.append([c, site])
                if u["possible"] and u[k]["challenge"] < 0.90 * u["possible"]:
                    misses.append([c, site])
        tests[k] = {
            "heavy": heavy,
            "miss": misses,
            "pass": not heavy
            and not misses
            and out["surviving"]["event"]["warning"][k],
        }
    return {"clocks": out, "criteria": tests}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["criteria"])
    for label, c in obj["clocks"].items():
        print(label, c["all"], c["event"])
