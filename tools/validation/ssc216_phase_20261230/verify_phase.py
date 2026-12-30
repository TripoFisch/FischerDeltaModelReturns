"""Verify angle, closure, retained support and sensitivity to vertical resolution."""

import json
import sys
from pathlib import Path

import grade
import numpy as np
import replay
from oscillatory import GRADE, harmonic

METRICS = ("mae", "rmse")


def run(model, archive):
    data = grade.score(model, archive, GRADE)
    summary = data["summary"]
    data["timing"] = {}
    for d in replay.DATES:
        prior = data["periods"][d]["ledger"]
        if prior["both"]["channel_hash"] != prior["phaseref"]["channel_hash"]:
            raise ValueError("Mismatched reference")
        report = json.loads((model / f"{d}-phase.json").read_bytes())
        for k, r in report.items():
            np.testing.assert_allclose(
                sum(v["holland_kg"] for v in r.values()),
                prior[k]["local"]["erosion_kg"],
                rtol=1e-10,
            )
            for field in ("eroded_kg", "holland_kg"):
                amount = sum(v[field] for v in r.values())
                for v in r.values():
                    v[field + "_percent"] = 100.0 * v[field] / amount
        data["timing"][d] = report
    convergence = data["convergence"] = {}
    for prefix in ("slab", "eddy"):
        a, b = prefix + "8", prefix + "16"
        comparison = convergence[prefix] = {"station_max": {}}
        for d in replay.DATES:
            with (
                np.load(model / f"{d}-{a}.npz") as x,
                np.load(model / f"{d}-{b}.npz") as y,
            ):
                np.testing.assert_array_equal(x["sites"], y["sites"])
                np.testing.assert_array_equal(x["times"], y["times"])
                delta = np.abs(x["ssc"].astype(float) - y["ssc"])
                comparison["station_max"][d] = dict(
                    zip(x["sites"].tolist(), delta.max(axis=0).tolist(), strict=True)
                )
        difference = max(
            value
            for row in comparison["station_max"].values()
            for value in row.values()
        )
        grades = {
            m: abs(
                summary[a]["grouped"]["all"][m] / summary[b]["grouped"]["all"][m] - 1
            )
            for m in METRICS
        }
        comparison.update(
            max_absolute_delta=difference,
            relative_grade_delta=grades,
            passed=max(grades.values()) <= 0.001 and difference <= 0.05,
        )
    for k in GRADE:
        r = summary[k]
        if r["quarter_hours"] != 17745 or r["matched"]["periods"] != 13:
            raise ValueError("Unexpected support")
        r["guards"]["station_periods"] = not r["regressions"]
        r["guards"]["resolution"] = all(
            v["passed"] for i, v in convergence.items() if k.startswith(i)
        )
        r["passes"] = all(r["guards"].values())
    err = data["harmonic_error"] = {}
    for y in (0.1, 1.0, 10.0, 50.0):
        x = 1j * y
        root = np.sqrt(x)
        exact = x * np.tanh(root) / (root - np.tanh(root))
        err[str(y)] = {str(n): abs(harmonic(x, n) / exact - 1) for n in (8, 16)}
    for key in ("slab8", "slab16", "eddy8", "eddy16"):
        row = summary[key]
        row["guards"]["high_frequency"] = bool(
            max(v[key[-1:] if key.endswith("8") else "16"] for v in err.values())
            <= 4.0e-4
        )
        row["passes"] = all(row["guards"].values())
    return data


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for k, r in data["summary"].items():
        if k in GRADE:
            print(
                k,
                *(round(r["grouped"]["all"][m], 5) for m in METRICS),
                r["regressions"],
                r["passes"],
            )
    print(data["convergence"], data["harmonic_error"])
