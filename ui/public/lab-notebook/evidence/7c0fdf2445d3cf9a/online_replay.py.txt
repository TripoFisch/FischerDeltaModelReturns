"""Independent online batch delivery versus all archived vector decisions."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import PERTURB
from frontier import panels
from innovation_rule import context, options
from receipts import save
from river_review import SLOTS, ReviewStream
from warning_clock import LATENCIES, choose, merge

REF = (
    Path(__file__).resolve().parents[1]
    / "budget216_innovation_20261230"
    / "results.json"
)


def deliveries(p, delay):
    # The measurement values are read by the stream only at the effective receipt.
    at = p.ready(delay)
    pos = np.flatnonzero(at <= p.end)
    ids = pos[np.argsort(at[pos], kind="stable")]
    for receipt, i, count in zip(
        *np.unique(at[ids], return_index=True, return_counts=True), strict=True
    ):
        yield (
            int(receipt),
            [(int(p.stamp(j)), float(p.x[j])) for j in ids[i : i + count]],
        )


def replay(p, delay):
    stream = ReviewStream()
    origin = p.stamp(p.start)
    batch = 0
    ignored = 0
    peak = 0
    records = []
    for arrival, row in deliveries(p, delay):
        batch += 1
        alert = stream.accept(arrival, row)
        peak = max(peak, stream.size)
        if alert is None:
            ignored += 1
        elif alert.measured_at > origin:
            records.append(alert)
    if peak > SLOTS:
        raise ValueError("Bounded memory")
    return (
        records,
        {"batches": batch, "no_advance": ignored, "reports": len(records)},
        peak,
    )


def compare(p, delay):
    data = p.x.copy()
    records, stats, peak = replay(p, delay)
    if not np.array_equal(data, p.x, equal_nan=True):
        raise ValueError("Archived values changed")
    # Establish independent references only after processing all receipts.
    d = choose(p, delay)
    if len(d.value) != len(records):
        raise ArithmeticError("Frontier disagreement")
    ctx = context(p, d)
    checks = {
        key: options(ctx, scale * d.value)["both"]
        for key, scale in {"ordinary": 1.0, **PERTURB}.items()
    }
    cases = {
        "support": 0,
        "clock": 0,
        "reading": 0,
        "time": 0,
        **dict.fromkeys(checks, 0),
    }
    natural = 0
    known = 0
    for i, item in enumerate(records):
        cases["time"] += int(
            item.measured_at != p.stamp(d.front.index[i])
            or item.available_at != d.front.receipt[i]
        )
        cases["reading"] += int(item.reading != d.value[i])
        cases["support"] += int(item.supported != ctx.support[i])
        cases["clock"] += int(item.coherent != ctx.coherent[i])
        natural += int(item.status == "review")
        known += int(item.supported)
        for name, factor in {"ordinary": 1.0, **PERTURB}.items():
            cases[name] += int(item.check(factor * item.reading) != checks[name][i])
    stats.update(natural=natural, supported=known, failures=cases)
    return stats, peak


def study(path):
    bank = list(panels(path))
    reference = json.loads(REF.read_bytes())["clock"]
    out = {}
    for c, delay in LATENCIES.items():
        by = {}
        high = 0
        for p in bank:
            row, peak = compare(p, delay)
            high = max(high, peak)
            by.setdefault(p.site, []).append(row)
        sites = {k: merge(v) for k, v in by.items()}
        same = all(
            v["natural"] == reference[c]["site"][k]["ordinary"]["both"]["alerts"]
            and v["supported"] == reference[c]["site"][k]["eligible"]
            for k, v in sites.items()
        )
        totals = merge(list(sites.values()))
        out[c] = {
            "sites": sites,
            "totals": totals,
            "max_slots": high,
            "agrees": same and not any(totals["failures"].values()),
        }
    return out


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    for label, z in obj.items():
        print(label, z["agrees"], z["max_slots"], z["totals"])
