"""Compare only development cases. No access to the fresh windows."""

import json

import numpy as np
from barrier import CASES
from zeedata import BOUT, TARGETS
from zeenetwork import run
from zeescore import assess

from harness import DUTCH, ROOT, development, diagnose, exact, save

CASES_DEV = ("continuous", "pia", "ordinary")


def compare(result, control, carrier, baseline_gate):
    h = result["hydraulics"]
    score = {}
    good = []
    for mask in ("paired", "both_00"):
        pairs = result["stations"]
        current = control["stations"]
        assert all(pairs[k][mask]["n"] == current[k][mask]["n"] for k in TARGETS)
        worst = (
            max(pairs[k][mask]["rmse"] / current[k][mask]["rmse"] for k in TARGETS) - 1
        )
        skill = 1.0 - result["mean_rmse"][mask] / control["mean_rmse"][mask]
        versus = 1.0 - result["mean_rmse"][mask] / carrier["mean_rmse"][mask]
        same_gate = 1.0 - result["mean_rmse"][mask] / baseline_gate["mean_rmse"][mask]
        score[mask] = {
            "reduction": skill,
            "worst_increase": worst,
            "reduction_over_exterior": versus,
            "reduction_over_same_gate": same_gate,
        }
        good.extend([worst <= 0.05, skill >= 0.01, versus > 0.0])
    health = {
        "closure_count": h["starts"] == control["hydraulics"]["starts"],
        "coincident_first_close": h["first_closed"]
        == control["hydraulics"]["first_closed"],
        "storage": h["net_storage_fraction_prism"] < 0.001,
        "power": h["worst_signed_power_w"] >= -1.0,
        "closure_leak": h["max_abs_flow_shut_m3s"] < 0.01,
        "coverage": result["minimum_coverage"] >= 0.90,
    }
    score["health"] = health
    score["passes"] = bool(all(good) and all(health.values()))
    return score


def evaluate(period, series, sim, step, which):
    base = json.loads((DUTCH / f"control-{period}-{step}.json").read_bytes())
    reference = base["current"]
    carrier = base["exterior"]
    unchanged = reference
    if which == "geometry":
        unchanged = json.loads((DUTCH / f"barriers-{period}-{step}.json").read_bytes())[
            "geometry"
        ]
    result = assess(period, series, sim)
    result["hydraulics"] = sim["info"]
    result["decision"] = compare(result, reference, carrier, unchanged)
    t, measured = exact(period, series)
    idx = np.searchsorted(sim["times"], t)
    assert np.array_equal(sim["times"][idx], t)
    if period == "continuous":
        model = {BOUT: sim["sea"][idx], **{k: sim["stages"][k][idx] for k in TARGETS}}
        result["propagation"] = diagnose(t, measured, model)
    return result


def retain(prefix, sim):
    folder = ROOT / "research"
    folder.mkdir(exist_ok=True)
    np.savez_compressed(
        folder / f"{prefix}.npz",
        times=sim["times"],
        closed=sim["closed"],
        q=sim["q"],
        interior=np.stack([sim["stages"][k] for k in TARGETS]),
    )


def suite(group, tests, steps=(300, 150), runner=None, gates=("current", "geometry")):
    outcomes = {}
    for period in CASES_DEV:
        series = development(period)
        for step in steps:
            scores = {}
            key = f"{group}-{period}-{step}"
            for name, change in tests.items():
                for gate in gates:
                    label = f"{name}_{gate}"
                    try:
                        if runner is None:
                            sim = run(period, series, step, CASES[gate], change)
                        else:
                            sim = runner(period, series, step, gate, change)
                        out = evaluate(period, series, sim, step, gate)
                    except (RuntimeError, ValueError, AssertionError) as err:
                        scores[label] = {
                            "failure": str(err),
                            "error_type": type(err).__name__,
                        }
                        print(
                            "unsupported",
                            key,
                            label,
                            type(err).__name__,
                            str(err)[:120],
                            flush=True,
                        )
                        continue
                    applied = out["decision"]["paired"]
                    print(
                        key,
                        label,
                        round(float(out["mean_rmse"]["paired"]), 4),
                        round(float(applied["worst_increase"]), 3),
                        out["decision"]["passes"],
                        flush=True,
                    )
                    retain(f"{key}-{label}", sim)
                    scores[label] = out
            save(key, scores)
            outcomes[key] = {k: v.get("decision", v) for k, v in scores.items()}
    save(group + "-ranking", outcomes)


if __name__ == "__main__":
    from sections import variants

    tests, geometry = variants()
    save("axis-inputs", geometry)
    suite("axis", tests)
