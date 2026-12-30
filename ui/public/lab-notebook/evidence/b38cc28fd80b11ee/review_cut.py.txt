"""Compare all pressures with both controls on unchanged support."""

import json
import sys
from math import sqrt
from pathlib import Path
from statistics import median

DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")


def pool(rows):
    n = sum(r["n"] for r in rows)
    if not n:
        return {}
    return {
        "n": n,
        "rmse": sqrt(sum(r["n"] * r["rmse"] ** 2 for r in rows if r["n"]) / n),
        "mae": sum(r["n"] * r["mae"] for r in rows if r["n"]) / n,
    }


def review(root):
    data = [json.loads((root / (d + ".json")).read_bytes()) for d in DAYS]
    for d, v in zip(DAYS, data, strict=True):
        assert v["day"] == d and v["continuity"] < 1e-7 and v["head_residual"] < 1e-8
    print(
        "Maximum balance and pressure residual",
        max(r["continuity"] for r in data),
        max(r["head_residual"] for r in data),
    )
    tests = [r["tests"] for r in data]
    summary = {}
    print("Peak absolute and range of RMS imposed heads, mm")
    for tag in data[0]["pressure"]:
        rows = [r["pressure"][tag] for r in data]
        print(
            tag,
            round(
                max(max(abs(t["minimum"]), abs(t["maximum"])) for t in rows) * 1000, 5
            ),
            *(round(f(t["rms"] for t in rows) * 1000, 5) for f in (min, max)),
        )
    print(
        "Mode MAE RMSE phase rising and retreat disagreements/gross wins vs original and same shape, maximum ratios, pass"
    )
    for name in tests[0]:
        pairs = {}
        for s in tests[0][name]["stations"]:
            for k in ("flow", "stage"):
                fit = pool([v[name]["stations"][s][k] for v in tests])
                if fit:
                    pairs[s, k] = fit
        rows = [v[name]["stations"]["TRN"]["flow"] for v in tests]
        lag = median(abs(r["delay"]) for r in rows if "delay" in r)
        trn = pairs["TRN", "flow"]
        assert trn["n"] == 9293
        summary[name] = (pairs, lag, rows)
        pulse = tests[4][name]["passage"]
        gates = [pulse[key] for key in ("rising", "falling_or_steady")]
        valid = all(
            v["wrong"] / v["n"] <= 0.1 and 0.8 <= v["gross"] <= 1.2 for v in gates
        )
        metrics = []
        for ref in ("identity_zero", name.split("_")[0] + "_zero"):
            baseline, delay, q0 = summary[ref]
            assert all(value["n"] == baseline[k]["n"] for k, value in pairs.items())
            maxratio = max(
                value["rmse"] / baseline[k]["rmse"] for k, value in pairs.items()
            )
            wins = sum(v["rmse"] < r["rmse"] for v, r in zip(rows, q0, strict=True))
            ok = all(
                trn[measure] < baseline["TRN", "flow"][measure]
                for measure in ("mae", "rmse")
            )
            valid = valid and ok and maxratio <= 1.01 and lag < delay and wins >= 5
            metrics.extend((wins, round(maxratio, 5)))
        print(
            name,
            *(round(v, 5) for v in (trn["mae"], trn["rmse"], lag)),
            *(f"{v['wrong']}/{v['n']} {v['gross']:.3f}" for v in gates),
            *metrics,
            valid,
        )
    print(
        "Envelope using observation as oracle. Shape, pooled flow RMSE floor, October rise and retreat sign misses and minimum and maximum gross"
    )
    for name in data[0]["envelopes"]:
        rows = [v["envelopes"][name]["all"] for v in data]
        r = sqrt(sum(v["rmse"] ** 2 * v["n"] for v in rows) / sum(v["n"] for v in rows))
        pulse = data[4]["envelopes"][name]
        print(
            name,
            round(r, 5),
            *(
                f"{v['impossible']}/{v['n']} {v['minimum_gross']:.4f} {v['maximum_gross']:.4f}"
                for v in (pulse["rising"], pulse["falling_or_steady"])
            ),
        )
        for trial, (pairs, _, _) in summary.items():
            if trial.startswith(name):
                assert r <= pairs["TRN", "flow"]["rmse"] + 1e-9


if __name__ == "__main__":
    review(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
