"""Compare moving plume energies with the previously completed local controls."""

import json
import sys
from pathlib import Path

import numpy as np
import replay
from plume import MODES
from score_work import better, emit, evaluate


def assess(obs, folder):
    result = evaluate(obs, folder, MODES)
    primary = result["all"]["all"]
    compare = {}
    for effect, mode, ref in (
        ("Bed", "directed", "ssc216_confluence_work_20261230/bed.json"),
        ("Lift", "lift", "ssc216_junction_lift_20261230/results.json"),
    ):
        baseline = json.loads((Path(__file__).resolve().parents[1] / ref).read_bytes())
        immediate = baseline["all"]["all"]
        if primary["both"] != immediate["both"] or primary["zero"] != immediate["zero"]:
            raise ValueError("Response baseline mismatch")
        main = "drift" + effect
        refined = "fine" + effect
        limit = {}
        energy = {}
        for d in replay.DATES:
            with (
                np.load(folder / f"{d}-{main}.npz") as old,
                np.load(folder / f"{d}-{refined}.npz") as new,
            ):
                np.testing.assert_array_equal(old["times"], new["times"])
                np.testing.assert_array_equal(old["sites"], new["sites"])
                delta = abs(old["ssc"].astype(float) - new["ssc"])
                limit[d] = {
                    s: v
                    for s, v in zip(
                        old["sites"].tolist(), delta.max(axis=0), strict=True
                    )
                }
            energy[d] = result["work"][d][main]["turbulence"]
            for action in ("rest", "drift", "fine", "friction"):
                states = result["work"][d]
                if (
                    states[action + "Bed"]["turbulence"]
                    != states[action + "Lift"]["turbulence"]
                ):
                    raise ValueError("Tracer affects presumed mechanics")
        relative = {
            k: abs(primary[main][k] / primary[refined][k] - 1) for k in ("mae", "rmse")
        }
        tests = {
            "prior_study": all(primary[main][k] < immediate[mode][k] for k in relative),
            "stationary": better(primary, main, "rest" + effect),
            "refine": max(v for z in limit.values() for v in z.values()) <= 0.05
            and max(relative.values()) < 0.001,
            "friction_clock": better(primary, "friction" + effect),
            "broad": result["guards"][main]["passes"],
        }
        compare[main] = {
            "tests": tests,
            "refinement": limit,
            "relative": relative,
            "advance": all(tests.values()),
            "energy": energy,
        }
    result["decision"] = compare
    return result


if __name__ == "__main__":
    emit(assess(Path(sys.argv[1]), Path(sys.argv[2])), Path(sys.argv[3]))
