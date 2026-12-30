"""Reconcile exact change differences at each sensor with their registered controls."""

import math
import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import ADDED, CLUSTERS, PRIOR, close, difference, read, samples

METHODS = [
    "original",
    "pair",
    "bulk",
    "phase",
    "trend",
    "between",
    "within",
    "total",
    "observed",
]
BANDS = ("all", "week1", "week2", "sun", "dark")


def verify(row, ref):
    result = {}
    assert tuple(row) == BANDS
    for key, r in row.items():
        if r is None:
            assert key != "all"
            result[key] = None
            continue
        n, a, b, u, v, w, i, j, y = r
        assert n > 0 and min(a, b, i, j, y) >= 0 and math.isfinite(sum(r))
        full = b * b - a * a
        assert abs(u + v + w - full) < 1e-9
        assert a * a >= i - 1e-9 and b * b >= j - 1e-9
        result[key] = [n, a, b, u, v, w, j - i, full - (j - i), full, y]
        if key == "all":
            assert n == ref[0] and abs(a - ref[4]) < 1e-8 and abs(b - ref[6]) < 1e-8
            assert abs(y - ref[2]) < 1e-8
    for bands in (BANDS[1:3], BANDS[3:]):
        items = [row[k] for k in bands if row[k]]
        assert sum(r[0] for r in items) == row["all"][0]
        for i in (1, 2, 3, 4, 5, 8):
            power = 2 if i in (1, 2, 8) else 1
            check = sum(r[0] * (r[i] ** power) for r in items) / row["all"][0]
            assert abs(check - row["all"][i] ** power) < 1e-8
    return result


def inspect(folder):
    src = read(folder, "changedrops")
    result = {}
    for h in ("0", "4"):
        raw = {"methods": METHODS, "issues": {}}
        fresh = {k: [] for k in sorted(ADDED)}
        for d, rec in src["issues"].items():
            report = {}
            for name, item in rec["sites"].items():
                ref = PRIOR["issues"][d]["sites"][name][h]["band"]["changes"]
                values = verify(item[h], ref)
                if name in ADDED:
                    fresh[name].append(values["all"])
                else:
                    report[name.removeprefix("cdec:")] = values
            raw["issues"][d] = {"scores": report}
        q = result[h] = {"new": {}}
        for name, rows in fresh.items():
            q["new"][name] = {
                "n": sum(z[0] for z in rows),
                "mean": {
                    k: fmean(z[j] for z in rows) for j, k in enumerate(METHODS, 1)
                },
            }
        for group in CLUSTERS:
            trials = {k: samples(raw, group, k, support="changes") for k in BANDS}
            stats = trials["all"]
            q[group] = {
                "bands": {
                    k: {"n": r["n"], "mean": r["mean"]} for k, r in trials.items()
                },
                "launch": stats["launch"],
                "site": stats["site"],
                "change": difference(stats, "pair", "original"),
            }
    return result


if __name__ == "__main__":
    close("changedrops", inspect)
