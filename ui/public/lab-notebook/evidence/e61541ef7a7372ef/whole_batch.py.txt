"""Whole-batch wall time and identical physical-support checks."""

import gc
from contextlib import nullcontext
from time import perf_counter
from unittest.mock import patch

import numpy as np
from fdmr_plugins.fvcom import correct

from pcg_step import TrialPressure
from pressure_audit import local_speed, pulse
from wave_fields import frames, load, lock, read, save


def execute(z, inputs, rows, trial):
    work = []

    def factory(grid, sea):
        result = TrialPressure(grid, sea)
        work.append(result)
        return result

    scope = patch.object(correct, "_PotentialFlow", factory) if trial else nullcontext()
    with scope:
        before = perf_counter()
        result = correct.match_crossings(
            z, z.join.tolist(), z.sea.tolist(), z.cc, inputs, rows, rows, z.q[rows]
        )
        duration = perf_counter() - before
    info = {"seconds": duration}
    if trial:
        state = work[0]
        assert len(work) == 1 and sum(state.count.values()) == len(rows)
        info.update(
            steps=dict(state.count),
            maximum=max(state.steps, default=None),
            residual=state.worst,
        )
    return result, info


def paired(z, meta, inputs, c, order, views=False):
    rows = c.rows[: len(inputs)]
    timings = {}
    outcomes = {}
    for k in order:
        gc.collect()
        outcomes[k], timings[k] = execute(z, inputs, rows, k == "B")
    actual = outcomes["A"]
    updated = outcomes["B"]
    assert np.array_equal(actual["seg"], updated["seg"])
    assert np.array_equal(actual["target"], updated["target"])
    sites = pulse(meta)
    strong = np.max(abs(z.q[:97:4, -6:]), axis=0) * 0.1
    new = exact = 0
    peak = max_view = worst_rms = added = 0.0
    for j, row in enumerate(rows):
        aa, bb = (outcomes[k]["data"][row] for k in "AB")
        a, b = (np.column_stack((r["u"], r["v"])) for r in (aa, bb))
        assert np.array_equal(a, c.ref[j]) and np.array_equal(aa["level"], bb["level"])
        exact += int(np.array_equal(a, b))
        delta = np.linalg.norm(a.astype(float) - b, axis=1)
        peak = max(peak, float(delta.max()))
        worst_rms = max(worst_rms, float(np.sqrt(np.mean(delta**2))))
        p, q = (
            local_speed(z, sites, a.astype(float)),
            local_speed(z, sites, b.astype(float)),
        )
        y = z.q[row, -6:]
        new += int(((abs(y) > strong) & (p * y < 0) & (q * y >= 0)).sum())
        added = max(
            added,
            float(np.linalg.norm(b, axis=1).max() / np.linalg.norm(a, axis=1).max()),
        )
        if views:
            for name in ("u_views", "v_views"):
                max_view = max(
                    max_view, float(np.max(abs(aa[name].astype(float) - bb[name])))
                )
                assert np.allclose(
                    bb[name].astype(float) - bb[name[0]],
                    inputs[row][name] - inputs[row][name[0]],
                    atol=1.0e-6,
                )
    target = actual["target"]

    def misses(r):
        return int((abs(r["after"] - target) > (0.0001 + 0.00001 * abs(target))).sum())

    direct = misses(actual)
    candidate = misses(updated)
    qerr = float(abs(actual["after"] - updated["after"]).max())
    criteria = {
        "motion": peak <= 1.0e-6 and worst_rms < 0.001 and added <= 1.1,
        "budgets": candidate == direct == 0 and qerr <= 0.001,
        "layers": max_view <= 1.0e-6,
        "strong": not new,
    }
    return {
        "times": timings,
        "order": order,
        "count": len(inputs),
        "identical": exact,
        "max_velocity": peak,
        "rms_max": worst_rms,
        "peak_ratio": added,
        "views": max_view,
        "direct_misses": direct,
        "candidate_misses": candidate,
        "incremental_flux": qerr,
        "introduced_strong": new,
        "checks": criteria,
        "passed": all(criteria.values()),
    }


def controls(z, inputs, c, meta):
    rows = c.rows[:4]
    test = {}
    for j in rows:
        u, v = inputs[j]["u"], inputs[j]["v"]
        test[j] = {
            **inputs[j],
            "u_views": np.stack([u + 0.03125, u - 0.03125]),
            "v_views": np.stack([v - 0.025, v + 0.025]),
        }
    views = paired(z, meta, test, c, "AB", True)
    bad = {j: {**inputs[j], "level": -z.depth - 1.0} for j in rows[:1]}
    faults = {}
    for code in "AB":
        try:
            execute(z, bad, rows[:1], code == "B")
        except ValueError as exc:
            faults[code] = str(exc)
    assert faults["A"] == faults["B"] and "dry crossing" in faults["A"]
    return {"views": views, "dry": faults}


def run(meta, name, repeat=False, check=False):
    z, source, c = load(meta, name)
    inputs = dict(frames(z, c.rows, c))
    batch = [
        paired(z, source, inputs, c, seq)
        for seq in (("AB", "BA", "AB") if repeat else ("AB",))
    ]
    timing = {
        k: float(np.median([v["times"][k]["seconds"] for v in batch])) for k in "AB"
    }
    print(name, len(c.rows), timing, max(v["max_velocity"] for v in batch), flush=True)
    return {
        "tests": batch,
        "median": timing,
        "ratio": timing["A"] / timing["B"],
        "numerical": all(v["passed"] for v in batch),
        "controls": controls(z, inputs, c, source) if check else None,
    }


def main():
    d = {"identity": lock("engine")}
    d["trial"] = run(read("wave")["trial"], "original", check=True)
    for name in ("original", "sleeve", "full"):
        src = read("reserve-" + name)["reference"]
        d[name] = run(src, name, repeat=name == "original")
    save("engine", d)


if __name__ == "__main__":
    main()
