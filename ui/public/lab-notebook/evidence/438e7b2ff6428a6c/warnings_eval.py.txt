"""Warning counts and pre-registered checks of conditional prior-value use."""

from __future__ import annotations

import sys

import numpy as np
from excursion_check import SITE, T
from frontier import panels
from receipts import save
from warning_clock import (
    LATENCIES,
    RULES,
    choose,
    followup,
    group_of,
    measures,
    merge,
    scored,
    tallies,
)


def collect(p, d):
    labels, waiting = followup(p, d)
    common = measures(p, d, 1), measures(p, d, 24)

    def assess(keep, prior):
        return {
            k: tallies(m, keep, prior)
            for k, m in zip(("hour", "day"), common, strict=True)
        }

    all_updates = np.ones(len(d.value), dtype=bool)
    out = {
        "updates": len(all_updates),
        "all": assess(all_updates, False),
        "missing_prior": int(np.sum(~d.retained)),
        "history_warning": int(np.sum(~d.history)),
        "no_context": assess(~d.history, False),
    }
    alerts = {}
    for rule in RULES:
        marked = d.flags[rule]
        v = {"eligible": int(d.eligible[rule].sum()), "raised": int(marked.sum())}
        v.update(
            {
                k: int(np.sum(marked & (labels == k)))
                for k in ("returned", "sustained", "other", "unknown")
            }
        )
        v["wait_seconds"] = int(np.sum(waiting[marked & (labels != "unknown")]))
        v.update(assess(marked, True))
        alerts[rule] = v
    out["flags"] = alerts
    return out


def audit(p, d):
    j = np.flatnonzero(p.stamp(d.front.index) == T)
    if len(j) != 1:
        raise ArithmeticError("Nominated point not visible")
    i = int(j[0])
    return {
        "history_warning": bool(not d.history[i]),
        "previous": bool(d.retained[i]),
        "fired": {k: bool(d.flags[k][i]) for k in RULES},
    }


def study(path):
    clocks = {}
    raw = list(panels(path))
    for nominal, delay in LATENCIES.items():
        stations = {}
        nominated = None
        for p in raw:
            d = choose(p, delay)
            station = stations.setdefault(group_of(p), {}).setdefault(p.site, [])
            station.append(collect(p, d))
            if p.site == SITE and p.day == "11-19":
                nominated = audit(p, d)
        groups = {
            g: merge([r for station in by.values() for r in station])
            for g, by in stations.items()
        }
        individual = {
            k: merge(vals) for by in stations.values() for k, vals in by.items()
        }
        clocks[nominal] = {
            "group": scored(groups),
            "stations": scored(individual),
            "event": nominated,
        }
    decision = {}
    for k in RULES:
        visible = all(
            z["event"]["history_warning"] or z["event"]["fired"][k]
            for z in clocks.values()
        )
        ratios = {
            label: {
                g: data["flags"][k]["raised"] / data["flags"][k]["eligible"]
                if data["flags"][k]["eligible"]
                else None
                for g, data in z["group"].items()
            }
            for label, z in clocks.items()
        }
        rate = all(
            v < 0.01 for by in ratios.values() for v in by.values() if v is not None
        )
        decision[k] = {
            "burden": ratios,
            "event_visible": visible,
            "review_only": visible and rate,
        }
    return {"clocks": clocks, "review": decision}


if __name__ == "__main__":
    result = study(sys.argv[1])
    save(result, sys.argv[2])
    for k, clock in result["clocks"].items():
        print(k, clock["event"])
        for g, report in clock["group"].items():
            print(
                g,
                report["updates"],
                report["history_warning"],
                [
                    (
                        n,
                        s["eligible"],
                        s["raised"],
                        s["returned"],
                        s["sustained"],
                        s["day"].get("prior_harmed"),
                    )
                    for n, s in report["flags"].items()
                ],
            )
        print(
            "triggering sites",
            [
                (s, [r["flags"][m]["raised"] for m in RULES])
                for s, r in clock["stations"].items()
                if any(r["flags"][m]["raised"] for m in RULES)
            ],
        )
