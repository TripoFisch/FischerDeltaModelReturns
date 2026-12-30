"""Repeated tidal forcing and optical-response checks using only the earlier clock."""

import json
import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import anchor
import numpy as np
import predict as p
import range_compare as base
import replay

PROJECT = base.project
GATES = ("peaks", "typical", "omit_peak", "joint")


def repeated(z):
    """Two separate earlier maxima, each away from its half's endpoints."""
    peak_limit = z.min() + 0.8 * np.ptp(z)
    half = len(z) // 2
    top = (
        np.flatnonzero((z[1:-1] >= peak_limit) & (z[1:-1] > z[:-2]) & (z[1:-1] > z[2:]))
        + 1
    )
    left = top[top < half - 1]
    right = top[top > half]
    return bool(
        len(left) and len(right) and z[left.min() : right.max()].min() < np.median(z)
    )


def evidence(y, x, delay):
    stop = 100 - delay
    kept = np.flatnonzero(np.isfinite(y[:stop]))
    first = kept[kept < stop // 2]
    second = kept[kept >= stop // 2]
    typical = True
    stable = True
    for train, test in ((first, second), (second, first)):
        diff = p.estimate(x, y, train, test) - y[test]
        null = np.median(y[train]) - y[test]
        rank = (0.50, 0.75)
        typical &= np.all(np.quantile(abs(diff), rank) < np.quantile(abs(null), rank))
        sub = np.delete(train, np.argmax(y[train]))
        try:
            dropped = p.estimate(x, y, sub, test) - y[test]
            ctrl = np.median(y[sub]) - y[test]
            stable &= (
                abs(dropped).mean() < abs(ctrl).mean()
                and dropped @ dropped < ctrl @ ctrl
            )
        except ValueError:
            stable = False
    tests = {
        "peaks": repeated(x[:stop, 0]),
        "typical": bool(typical),
        "omit_peak": bool(stable),
    }
    return {**tests, "joint": all(tests.values())}


def forecast(history, x, delay, gate):
    out, details = PROJECT(history, x, delay)
    if details["state"] == "active":
        details["checks"] = evidence(history, x, delay)
        if not details["checks"][gate]:
            for key in base.MODES[2:]:
                out[key] = out["hold"]
            details["state"] = "withheld"
    return out, details


def run(water, model, archive):
    flow = {d: p.predictors(water, d) for d in replay.DATES}
    cases = list(anchor.evidence(model, archive))
    ref = json.loads((Path(__file__).resolve().parent / "support.json").read_bytes())
    out = {}
    for delay in (0, 8, 24):
        for q in (None, 25, 50, 75):
            name = f"lag_{delay // 4}_optical_{q}"
            data = out[name] = {}
            for gate in GATES:
                with patch.object(base, "project", partial(forecast, gate=gate)):
                    row = base.analysis(cases, flow, delay, q)
                prev = ref[name]
                assert set(row["active"]) <= set(prev["active"])
                for k in ("hold", "median"):
                    assert row["summary"][k] == prev["summary"][k]
                data[gate] = {
                    "active": row["active"],
                    "guards": row["guards"],
                    "scores": {k: v["all"] for k, v in row["summary"].items()},
                }
                if q is None:
                    data[gate]["sites"] = {
                        site: {
                            "checks": v["prior"].get("checks"),
                            "scores": {k: s["all"] for k, s in v["scores"].items()},
                        }
                        for site, v in row["records"].items()
                    }
    return out


if __name__ == "__main__":
    results = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for name, rows in results.items():
        if name.endswith("None"):
            for k, row in rows.items():
                print(
                    name,
                    k,
                    row["active"],
                    [
                        (m, round(v["mae"], 4), round(v["rmse"], 4))
                        for m, v in row["scores"].items()
                        if m in ("power", "level", "feature")
                    ],
                    sum(r["passes"] for r in row["guards"].values()),
                )
