"""Directly compare disturbance detection with the unchanged earlier detector."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import PERTURB, scheduled
from frontier import panels
from innovation_rule import OPTIONS, context, options
from phase_projection import group
from receipts import save
from warning_clock import LATENCIES, choose, merge

REF = (
    Path(__file__).resolve().parents[1]
    / "budget216_injection_20261230"
    / "results.json"
)


def score(d, ctx, ids):
    z = d.front
    actual = options(ctx, d.value)
    output = {
        "eligible": int(ctx.support.sum()),
        "clock": int(ctx.coherent.sum()),
        "trials": len(ids),
        "ordinary": {},
    }
    critical = d.flags["motion"]
    for k, f in actual.items():
        output["ordinary"][k] = {
            "alerts": int(f.sum()),
            "near": int(np.sum(np.diff(z.receipt[f]) <= 7200)),
            "abrupt": int((f & critical).sum()),
            "reference": int(critical.sum()),
        }
    for label, value in PERTURB.items():
        perturbation = value * d.value
        signals = options(ctx, perturbation)
        change = abs(d.value[ids] - perturbation[ids])
        record = {}
        for level, use in (("five", change >= 5), ("nonzero", change > 0)):
            y = {"n": int(use.sum()), "supported": int((use & ctx.support[ids]).sum())}
            for k, active in signals.items():
                y[k] = int(np.sum(active[ids] & use))
            record[level] = y
        output[label] = record
    return output


def verify(w, frozen):
    control = frozen["ordinary"]["relative"]
    if (
        w["eligible"] != control["eligible"]
        or w["ordinary"]["relative"]["alerts"] != control["warnings"]
        or w["trials"] != frozen["available"]
    ):
        raise ValueError("Reference alarm or support mismatch")
    for label in PERTURB:
        for level in ("five", "nonzero"):
            r = frozen["injection"][label][level]
            y = w[label][level]
            if (
                y["n"] != r["n"]
                or y["relative"] != r["relative"]["caught"]
                or y["supported"] != r["relative"]["eligible"]
            ):
                raise ValueError("Reference challenge mismatch")


def decide(output):
    tests = {}
    for k in OPTIONS:
        clocks = {}
        for c, r in output.items():
            losses = []
            successes = 0
            high = []
            preserved = True
            for g, u in r["group"].items():
                for what in ("zero", "tenfold"):
                    y = u[what]["five"]
                    if y["n"] and y[k] < 0.9 * y["n"]:
                        losses.append([g, what])
            for site, u in r["site"].items():
                v = u["ordinary"][k]
                if u["eligible"] >= 100 and v["alerts"] >= 0.01 * u["eligible"]:
                    high.append(site)
                if site != "11303500":
                    scores = [u[label]["five"] for label in ("zero", "tenfold")]
                    successes += int(
                        all(y["n"] and y[k] >= 0.8 * y["n"] for y in scores)
                    )
                if (
                    site in ("GRL", "11303500")
                    and c == "uniform_15m"
                    and v["abrupt"] != v["reference"]
                ):
                    preserved = False
            alerts = r["all"]["ordinary"][k]["alerts"]
            clocks[c] = {
                "below": losses,
                "passing_sites": successes,
                "over": high,
                "event_guard": preserved,
                "pass": not losses
                and successes >= 3
                and not high
                and preserved
                and alerts <= (58 if c == "uniform_15m" else 2),
            }
        tests[k] = {"clock": clocks, "pass": all(v["pass"] for v in clocks.values())}
    return tests


def study(path):
    reference = json.loads(REF.read_bytes())["clocks"]
    bank = list(panels(path))
    out = {}
    for c, delay in LATENCIES.items():
        stations = {}
        groups = {}
        for p in bank:
            d = choose(p, delay)
            ctx = context(p, d)
            if np.any(ctx.support & ~d.history):
                raise ArithmeticError("Unknown context")
            w = score(d, ctx, scheduled(p, d.front))
            stations.setdefault(p.site, []).append(w)
            groups.setdefault(group(p), []).append(w)
        sites = {u: merge(v) for u, v in stations.items()}
        for u, r in sites.items():
            verify(r, reference[c]["site"][u])
        out[c] = {
            "site": sites,
            "group": {u: merge(v) for u, v in groups.items()},
            "all": merge(list(sites.values())),
        }
    return {"clock": out, "gates": decide(out)}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["gates"])
    for label, by in obj["clock"].items():
        a = by["all"]
        print(label, a["ordinary"])
        for k in PERTURB:
            print(k, a[k]["five"])
        print("tide", by["group"]["freeport"]["zero"]["five"])
