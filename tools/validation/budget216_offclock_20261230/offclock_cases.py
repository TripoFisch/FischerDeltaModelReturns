"""Complementary challenge timing. All previous trials excluded from perturbation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import PERTURB, scheduled
from frontier import STEP, panels
from innovation_results import decide, score
from innovation_rule import OPTIONS, context, options
from phase_projection import group
from receipts import save
from warning_clock import LATENCIES, choose, merge

BASE = (
    Path(__file__).resolve().parents[1]
    / "budget216_innovation_20261230"
    / "results.json"
)


def sample(p, d):
    prior = scheduled(p, d.front)
    mask = np.ones(len(d.value), bool)
    mask[prior] = False
    if mask.sum() + len(prior) != len(d.value):
        raise ArithmeticError("Repeated trial")
    return np.flatnonzero(mask)


def crossings(x, idx):
    """After the decisions only. Adjacent measured quarters crossing or touching zero."""
    adjacent = np.isfinite(x[1:]) & np.isfinite(x[:-1]) & (x[1:] * x[:-1] <= 0)
    lo = np.maximum(0, idx - 8)
    hi = np.minimum(len(x) - 1, idx + 8)
    total = np.r_[0, adjacent.cumsum()]
    return total[hi] > total[lo]


def evaluate(p, d):
    ctx = context(p, d)
    ids = sample(p, d)
    baseline = score(d, ctx, ids)
    base = options(ctx, d.value)
    for mode, factor in PERTURB.items():
        current = factor * d.value
        detected = options(ctx, current)
        deviation = abs(current[ids] - d.value[ids])
        for k in OPTIONS:
            added = detected[k][ids] & ~base[k][ids]
            for key, use in (("five", deviation >= 5), ("nonzero", deviation > 0)):
                baseline[mode][key][k + "_new"] = int(np.sum(added & use))
    zero = options(ctx, np.zeros_like(d.value))["both"]
    z = d.front
    lag = z.receipt - p.stamp(z.index)
    pos = np.arange(len(d.value))

    def split(m):
        m = m[ids] & (abs(d.value[ids]) >= 5)
        return {
            "n": int(m.sum()),
            "detected": int(np.sum(m & zero[ids])),
            "unavailable": int(np.sum(m & ~ctx.support[ids])),
            "new": int(np.sum(m & zero[ids] & ~base["both"][ids])),
        }

    trend = ctx.coherent
    low = abs(d.value) < 0.25 * d.scale
    signed = crossings(p.x, z.index)
    gap = z.index - z.before
    fresh = lag <= STEP
    baseline["advances"] = len(pos)
    baseline["zero_split"] = {
        k: split(mask)
        for k, mask in {
            "phase": trend,
            "other": ~trend,
            "small": low,
            "large": abs(d.value) >= 0.25 * d.scale,
            "crossing": signed,
            "no_crossing": ~signed,
            "crossing_phase": signed & trend,
            "steady_phase": ~signed & trend,
            "last_quarter": (gap == 1) & (z.before >= 0),
            "older": (gap > 1) & (z.before >= 0),
            "unknown": z.before < 0,
            "fast": fresh,
            "medium": (lag > STEP) & (lag <= 3600),
            "slow": lag > 3600,
        }.items()
    }
    return baseline


def study(path):
    expected = json.loads(BASE.read_bytes())["clock"]
    feed = list(panels(path))
    result = {}
    for name, delay in LATENCIES.items():
        groups = {}
        stations = {}
        for p in feed:
            item = evaluate(p, choose(p, delay))
            groups.setdefault(group(p), []).append(item)
            stations.setdefault(p.site, []).append(item)
        by = {u: merge(v) for u, v in stations.items()}
        for key, row in by.items():
            check = expected[name]["site"][key]
            if (
                row["ordinary"] != check["ordinary"]
                or row["eligible"] != check["eligible"]
                or row["trials"] + check["trials"] != row["advances"]
            ):
                raise ArithmeticError("Frozen control mismatch")
        result[name] = {
            "site": by,
            "group": {k: merge(y) for k, y in groups.items()},
            "all": merge(list(by.values())),
        }
    verdict = decide(result)
    gaps = []
    for label, r in result.items():
        for k, v in r["group"].items():
            for key in ("zero", "tenfold"):
                row = v[key]["five"]
                if row["n"] and row["both_new"] < 0.90 * row["n"]:
                    gaps.append([label, k, key])
    return {
        "clock": result,
        "gates": verdict,
        "new_loss": gaps,
        "consensus_passes": not gaps and verdict["both"]["pass"],
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["consensus_passes"], obj["new_loss"], obj["gates"]["both"])
    for k, u in obj["clock"].items():
        y = u["all"]
        print(k, y["advances"], y["trials"])
        print(
            [
                (
                    label,
                    y[label]["five"]["n"],
                    y[label]["five"]["both"],
                    y[label]["five"]["both_new"],
                )
                for label in PERTURB
            ]
        )
        print("freeport", u["group"]["freeport"]["zero"]["five"])
        print(
            [
                (label, z["n"], z["detected"], z["new"])
                for label, z in y["zero_split"].items()
            ]
        )
