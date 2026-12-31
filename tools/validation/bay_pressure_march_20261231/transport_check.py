"""Reconstruction from each starting property. Later properties are comparison only."""

from hashlib import sha256
from time import perf_counter

import numpy as np
from acquire import ensure
from audit import save, utc
from corridor_inputs import parser
from march_inputs import FIELDS, prepare, read_property
from transport_steps import METHODS, evolve, interval

WINDOWS = ((0, 12), (0, 4), (4, 8), (8, 12))


def digest(c):
    return sha256(np.ascontiguousarray(c, dtype="<f8").tobytes()).hexdigest()


def assess(p, initial, results, expected, stop):
    estimates = {"hold": initial, **{k: v.final for k, v in results.items()}}
    out = {}
    for key, ids in p.sites.items():
        if not ids.any():
            continue
        area = p.g.area[ids]
        weight = p.V[2 * stop, ids]
        region = {}
        for j, name in enumerate(FIELDS):
            start = initial[j, ids]
            end = expected[j, ids]
            tests = {}
            for method, c in estimates.items():
                err = c[j, ids] - end
                delta = abs(err) - abs(start - end)
                tests[method] = {
                    "area_rms": float(np.sqrt(np.average(err**2, weights=area))),
                    "volume_rms": float(np.sqrt(np.average(err**2, weights=weight))),
                    "volume_bias": float(np.average(err, weights=weight)),
                    "improved": int((delta < -1e-10).sum()),
                    "worse": int((delta > 1e-10).sum()),
                }
            region[name] = tests
        out[key] = region
    return out


def run(p, multiple=1, balanced=False):
    output = []
    for start, stop in WINDOWS:
        plan = interval(p, start, stop)
        initial = read_property(p, start)
        original = digest(initial)
        results = {}
        for method in METHODS:
            tic = perf_counter()
            result = evolve(plan, initial, method, multiple, balanced)
            print(start, stop, method, round(perf_counter() - tic, 2), flush=True)
            known = p.residual[2 * start : 2 * stop].sum(0)
            difference = float(np.max(abs(result.other_water - known) / plan.V[0]))
            ensure(difference < 1.0e-9, "signed rate or volume ledger mismatch")
            result.summary["water_relative"] = difference
            result.summary["final_sha256"] = digest(result.final)
            results[method] = result
        ensure(digest(initial) == original, "changed input")
        # The solver saw only a detached hydrodynamic interval and the initial
        # scalar fields. Decode the target for comparison after all variants.
        target = read_property(p, stop)
        tests = assess(p, initial, results, target, stop)
        output.append(
            {
                "start": utc(p.times[start]),
                "finish": utc(p.times[stop]),
                "hours": stop - start,
                "initial_sha256": original,
                "target_sha256": digest(target),
                "scores": tests,
                "ledger": {k: v.summary for k, v in results.items()},
            }
        )
    return {"balanced": balanced, "fields": FIELDS, "step_multiplier": multiple, "windows": output}


if __name__ == "__main__":
    cli = parser()
    cli.add_argument("--refine", action="store_true")
    cli.add_argument("--balanced", action="store_true")
    a = cli.parse_args()
    save(a.out, run(prepare(a), 2 if a.refine else 1, a.balanced))
