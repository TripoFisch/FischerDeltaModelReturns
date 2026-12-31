"""Diagnose sequences of misses at the same station, preserving every observation."""

import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import score_salt
from band_lock import PIN, digest
from band_score import score
from relax_widths import METHODS
from score_widths import LOCK

Q = "specific_conductance"
HERE = Path(__file__).resolve().parent


def classify(times, sides, gap):
    if len(times) != len(sides) or any(b <= a for a, b in pairwise(times)):
        raise ValueError("observation time order")
    result = []
    n = len(sides)
    i = 0
    while i < n:
        if not sides[i]:
            result.append("inside")
            i += 1
            continue
        j = i + 1
        while j < n and sides[j] == sides[i] and times[j] - times[j - 1] <= gap:
            j += 1
        label = "short_or_edge"
        if j - i >= 3:
            label = "sustained"
        elif (
            j - i == 1
            and 0 < i < n - 1
            and sides[i - 1] == sides[i + 1] == 0
            and max(times[i] - times[i - 1], times[i + 1] - times[i]) <= gap
        ):
            label = "isolated"
        result.extend([label] * (j - i))
        i = j
    return result


def predictions(sample, bands):
    rows = defaultdict(list)
    totals = Counter()
    for r, day, obs, target, err in sample:
        if r["param"] != Q or (r["block"] == "full" and day != 1):
            continue
        s = r["site"]
        w = "d01" if r["block"] == "full" else r["block"]
        totals[w, s] += 1
        v = bands.get((r["issue"], s), {}).get(str(target))
        if not v:
            continue
        pred = r["forecast"]["excess"][r["index"][target]]
        actual = pred - err["excess"]
        low, high, *_ = score(pred, actual, v[METHODS.index("cap")])
        side = low - high
        shared = all(side * err[k] > 0 for k in ("DSM2", "issued", "hold"))
        closer = abs(err["hold"]) < abs(err["excess"])
        rows[w, s, r["issue"]].append(
            (obs, side, shared, closer, (target - r["pub"]) / 3600, err["excess"])
        )
    return rows, totals


def analyze(rows, totals, gap):
    by = defaultdict(list)
    for (w, s, _), forecast in rows.items():
        f = sorted(forecast)
        tags = classify([v[0] for v in f], [v[1] for v in f], gap * 3600)
        by[w, s].extend(
            [((s, v[0]), *v[1:], tag) for v, tag in zip(f, tags, strict=True)]
        )
    path = HERE.parent / "delta_salt_weathering_20261231/station.csv"
    with path.open() as f:
        for v in csv.DictReader(f):
            w, s = v["window"], v["station"]
            if (v["quantity"], v["method"], v["weight"]) != (Q, "cap", "pair") or (
                w,
                s,
            ) not in totals:
                continue
            a = by[w, s]
            assert len(a) == int(v["supported"]) and totals[w, s] == int(v["total"])
            for tag, code in [("below", 1), ("above", -1)]:
                if a:
                    assert math.isclose(
                        mean(int(t[1] == code) for t in a),
                        float(v[tag]),
                        abs_tol=1.0e-10,
                    )
    for (w, s), data in list(by.items()):
        by[w, "ALL"].extend(data)
    out = []
    for (w, s), data in sorted(by.items()):
        counts = Counter(x[0] for x in data)
        for label, code in (("low", 1), ("high", -1)):
            misses = [x for x in data if x[1] == code]
            for weight in ("pair", "reading"):
                out.append(describe(misses, w, s, gap, label, weight, counts))
    return out


def describe(rows, w, s, gap, label, weight, counts):
    weights = [1 / counts[v[0]] if weight == "reading" else 1 for v in rows]
    total = sum(weights)

    def avg(fun):
        return (
            sum(u * fun(v) for u, v in zip(weights, rows, strict=True)) / total
            if total
            else None
        )

    return {
        "window": w,
        "station": s,
        "gap": gap,
        "side": label,
        "weight": weight,
        "pairs": sum(counts.values()),
        "readings": len(counts),
        "misses": len(rows),
        "distinct_misses": len({v[0] for v in rows}),
        "mass": total,
        "sustained": avg(lambda v: v[-1] == "sustained"),
        "isolated": avg(lambda v: v[-1] == "isolated"),
        "short_or_edge": avg(lambda v: v[-1] == "short_or_edge"),
        "controls_agree": avg(lambda v: v[2]),
        "hold_closer": avg(lambda v: v[3]),
        "first6": avg(lambda v: v[4] <= 6),
        "through12": avg(lambda v: v[4] <= 12),
        "through24": avg(lambda v: v[4] <= 24),
        "bias": avg(lambda v: v[5]),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("store", "prior", "folder", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    f = a.folder / "widths.jsonl"
    assert digest(f) == LOCK
    bands = {}
    for line in f.open():
        r = json.loads(line)
        if r["quantity"] == Q:
            key = r["issue"], r["site"]
            assert key not in bands
            bands[key] = r["widths"]
    with patch.object(score_salt, "PIN", PIN):
        data = score_salt.recover(a.store, a.prior)
    assert score_salt.reproduce(data) == 56418
    rows, totals = predictions(data, bands)
    assert len(totals) == 69
    out = analyze(rows, totals, 6) + analyze(rows, totals, 3)
    a.dest.mkdir(mode=0o700)
    score_salt.save(
        a.dest / "support.csv",
        [
            {
                "window": w,
                "station": s,
                "total": n,
                "supported": sum(
                    len(v) for (a, b, _), v in rows.items() if (w, s) == (a, b)
                ),
            }
            for (w, s), n in sorted(totals.items())
        ],
    )
    score_salt.save(a.dest / "sequences.csv", out)
    print(len(out), len(totals))


if __name__ == "__main__":
    main()
