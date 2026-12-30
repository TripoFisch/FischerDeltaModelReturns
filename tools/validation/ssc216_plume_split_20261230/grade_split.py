"""Check split convergence separately from measured performance."""

import json
import sys
from pathlib import Path

import numpy as np
from energy_split import MODES
from score_work import better, emit, evaluate


def peak(limits):
    return max(x for r in limits.values() for x in r.values())


def assess(obs, folder):
    result = evaluate(obs, folder, MODES)
    prev = (
        Path(__file__).resolve().parents[1]
        / "ssc216_plume_precision_20261230/results.json"
    )
    nominal = json.loads(prev.read_bytes())
    main = result["all"]["all"]
    for name in ("both", "zero"):
        if main[name] != nominal["all"]["all"][name]:
            raise ValueError("Benchmarks changed")
    decisions = {}
    for process in ("Bed", "Lift"):
        key, fine = "drift" + process, "fine" + process
        limits = {}
        for d, states in result["work"].items():
            for prefix in ("drift", "fine"):
                if (
                    states[prefix + "Bed"]["turbulence"]
                    != states[prefix + "Lift"]["turbulence"]
                ):
                    raise ValueError("Mechanics depend on sediment response")
            with (
                np.load(folder / f"{d}-{key}.npz") as a,
                np.load(folder / f"{d}-{fine}.npz") as b,
            ):
                for k in ("times", "sites"):
                    np.testing.assert_array_equal(a[k], b[k])
                z = abs(a["ssc"].astype(float) - b["ssc"])
                limits[d] = {
                    s: float(v)
                    for s, v in zip(a["sites"].tolist(), z.max(axis=0), strict=True)
                }
        earlier = peak(nominal["decision"][key]["refinement"])
        relative = {m: abs(main[key][m] / main[fine][m] - 1) for m in ("mae", "rmse")}
        numerical = peak(limits) < min(0.05, earlier) and max(relative.values()) < 0.001
        decisions[key] = {
            "prior_peak": earlier,
            "peak": peak(limits),
            "refinement": limits,
            "relative": relative,
            "numeric": numerical,
            "both_errors": better(main, key),
            "broad": result["guards"][key]["passes"],
            "advance": numerical
            and better(main, key)
            and result["guards"][key]["passes"],
        }
    result["decision"] = decisions
    return result


if __name__ == "__main__":
    emit(assess(Path(sys.argv[1]), Path(sys.argv[2])), Path(sys.argv[3]))
