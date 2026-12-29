"""Keep a measured reach offset during a stable release instead of replacing it."""

import sys

import numpy as np

from gridley_bench import cycle
from gridley_history import NOMINAL, TARGET, change
from gridley_issued import groups
from gridley_metrics import by_case, influence, matched
from gridley_predict import SOURCES, joined, raw
from gridley_sources import DATES, save
from gridley_transition import PRIMARY, candidates


def candidate(h, path):
    r = h.q["THA85"][:-3]
    g = h.q["GRL20"][3:]
    q, age = h.last("GRL20")
    release, _ = h.last("THA85")
    start = joined(path, q)
    same = candidates(path, h)[PRIMARY]
    raised = path[1:] - path[0]
    weight = np.clip((TARGET - 24) / 48.0, 0.0, 1.0)
    out = {"joined": start, "unchanged_transition": same, "hold": np.full(336, q)}
    support = {"age": age}
    for hours in (24, 72):
        use = np.isfinite(g[-hours:]) & np.isfinite(r[-hours:]) & (r[-hours:] > 0)
        support["pairs_" + str(hours)] = int(use.sum())
        if use.sum() >= hours // 2:
            a, b = g[-hours:][use], r[-hours:][use]
            offset = release + np.median(a - b)
            ratio = release * np.median(a / b)
            for k, v in (("offset", offset), ("ratio", ratio)):
                out[k + str(hours)] = (1.0 - weight) * start + weight * np.maximum(
                    0.0, v + raised
                )
        else:
            for k in ("offset", "ratio"):
                out[k + str(hours)] = start
    known = h.q["THA85"][-24:]
    known = known[np.isfinite(known)]
    changed = bool(len(known) >= 2 and change(known.min(), known.max()) != 0)
    gate = change(path[0], path[1:]) != 0
    out["active_only"] = np.where(changed | gate, same, start)
    # Compare a pair of starting estimates against a fixed tolerance.
    agreement = abs(q - release) <= 0.05 * max(q, release)
    # If THA and the agency agree, anchoring to THA is supported as well.
    provider = abs(path[0] - release) <= 0.05 * max(path[0], release)
    out["corroborated"] = same if agreement or provider else start
    support.update(changed=changed, corroborated=bool(agreement or provider))
    present = np.isfinite(path[1:])
    return {k: np.where(present, v, np.nan) for k, v in out.items()}, support


def run(group, source, omitted):
    rows = []
    support = {}
    for tag in DATES[group]:
        path = raw(group, tag, source)
        if not np.isfinite(path[1]):
            continue
        row, h = cycle(group, tag, omitted)
        row["f"], support[tag] = candidate(h, path)
        rows.append(row)
    if not rows:
        return {"support": 0}
    keys = list(rows[0]["f"])
    return {
        "support": len(rows),
        "history": support,
        "scores": matched(rows, keys),
        "cases": by_case(rows, keys),
        "omissions": influence(
            rows, ["joined", "offset24", "active_only", "corroborated"]
        ),
    }


def main(mode):
    for group in groups(mode):
        result = {}
        for s in SOURCES:
            result[s] = {
                name: run(group, s, n)
                for name, n in (("launch", 1), ("nominal", NOMINAL))
            }
            if s == "mean" and result[s]["launch"]["support"]:
                print(
                    group,
                    {
                        k: round(float(v["rmse"]), 2)
                        for k, v in result[s]["launch"]["scores"]["all"].items()
                    },
                )
        save("quiet-" + group, result)


if __name__ == "__main__":
    main(sys.argv[1])
