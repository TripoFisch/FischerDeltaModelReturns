"""Score equal-target uncertainty ranges. Do not modify or refit their centers."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import score_salt
from band_lock import NAMES, PIN, digest

LOCK = "45f53384a78eeddaf682ae9eaf3a43d3b8f44d3b6a3beef4b2862640fe553f44"


def score(pred, value, width):
    if width < 0 or pred < 0:
        raise ValueError("invalid interval")
    lo, hi = max(pred - width, 0), pred + width
    gap = max(lo - value, value - hi, 0.0)
    return (int(value < lo), int(value > hi), hi - lo, hi - lo + 20 * gap)


def calculate(rows, distinct):
    weight = Counter(m[0] for m in rows)
    denominator = len(weight) if distinct else len(rows)

    def avg(k):
        return sum(v[k] / (weight[t] if distinct else 1) for t, v in rows) / denominator

    low, high = avg(0), avg(1)
    return {
        "coverage": 1.0 - low - high,
        "below": low,
        "above": high,
        "width": avg(2),
        "score": avg(3),
    }


def report(sample, forecasts, methods=NAMES):
    bykey = defaultdict(list)
    totals = Counter()
    for r, d, observed, target, errors in sample:
        rec = forecasts.get((r["issue"], r["site"], r["param"]), {}).get(str(target))
        for window in score_salt.bands(r, d, observed, target):
            if window.endswith("_exact"):
                continue
            key = (r["param"], window, r["site"])
            totals[key] += 1
            if rec is None:
                continue
            assert "excess" in errors and "hold" in errors and rec[-1] >= 100
            pred = r["forecast"]["excess"][r["index"][target]]
            value = pred - errors["excess"]
            bykey[key].append((observed, pred, value, rec))
    summary = []
    detail = []
    group = defaultdict(list)
    for (q, w, s), count in sorted(totals.items()):
        rows = bykey[q, w, s]
        for distinct in (False, True):
            unit = "reading" if distinct else "pair"
            for j, method in enumerate(methods):
                items = [(t, score(pred, y, rec[j])) for t, pred, y, rec in rows]
                metrics = (
                    calculate(items, distinct)
                    if rows
                    else dict.fromkeys(("coverage", "below", "above", "width", "score"))
                )
                if method == "static":
                    base = metrics["score"]
                row = dict(
                    quantity=q,
                    window=w,
                    station=s,
                    weight=unit,
                    method=method,
                    total=count,
                    supported=len(rows),
                    distinct=len({r[0] for r in items}),
                    missing=count - len(rows),
                    **metrics,
                    beats_static=metrics["score"] < base if rows else None,
                )
                detail.append(row)
                group[q, w, unit, method].append(row)
    for (q, w, u, m), records in group.items():
        valid = [r for r in records if r["supported"]]

        def station_avg(key, valid=valid):
            return mean(x[key] for x in valid) if valid else None

        wins = sum(r["beats_static"] for r in valid)
        cov = station_avg("coverage")
        summary.append(
            {
                "quantity": q,
                "window": w,
                "weight": u,
                "method": m,
                "stations": len(records),
                "supported": len(valid),
                "pairs": sum(x["supported"] for x in records),
                "missing": sum(x["missing"] for x in records),
                "coverage": cov,
                "below": station_avg("below"),
                "above": station_avg("above"),
                "width": station_avg("width"),
                "score": station_avg("score"),
                "beats_static": wins,
                "passed": cov is not None
                and abs(cov - 0.9) <= 0.05
                and wins * 2 > len(records),
            }
        )
    return summary, detail


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("store", "prior", "folder"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    f = a.folder / "widths.jsonl"
    assert (
        digest(f)
        == LOCK
        == json.loads((a.folder / "bands.json").read_bytes())["widths"]
    )
    forecasts = {}
    for line in f.open():
        r = json.loads(line)
        key = r["issue"], r["site"], r["quantity"]
        assert key not in forecasts
        forecasts[key] = r["widths"]
    with patch.object(score_salt, "PIN", PIN):
        sample = score_salt.recover(a.store, a.prior)
    assert score_salt.reproduce(sample) == 56418
    summary, detail = report(sample, forecasts)
    for label, table in (("station", detail), ("summary", summary)):
        score_salt.save(a.folder / (label + ".csv"), table)
        print(label, len(table))
    for q in ("specific_conductance", "salinity"):
        for m in NAMES[1:]:
            tests = [
                s
                for s in summary
                if s["method"] == m
                and s["quantity"] == q
                and s["window"] in {"d01", "d14", "full", "late", "latest"}
            ]
            assert len(tests) == 10
            print(q, m, sum(t["passed"] for t in tests), "/", len(tests))


if __name__ == "__main__":
    main()
