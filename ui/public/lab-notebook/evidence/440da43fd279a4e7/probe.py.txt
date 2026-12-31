"""Numerical alternatives for composition of unmatched inflow, no adjustment to rates."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save, utc
from layers import collapse, momentum, property_at, stacked
from march_inputs import FIELDS, parser, prepare, read_property
from storage import clock, integrate
from transport_check import WINDOWS, assess, digest
from transport_steps import interval


def totals(c, n, trial):
    i = np.tile(c, n)

    def part(x):
        return float(x[i].sum())

    out = {"incoming": part(trial.supply), "outgoing": part(trial.loss)}
    storage = {}
    for key, state in trial.states.items():
        storage[key] = {
            "capacity": part(state.cap),
            "supplied": part(state.source),
            "overflow": part(state.sink),
            "retained": part(state.gained),
            "returned": part(state.back),
            "remaining": part(state.water),
        }
    out["treatments"] = storage
    return out


def analyze(p, s, steps, n):
    outputs = []
    sigma = np.ones(1) if n == 1 else s.sigma
    edge = np.tile(p.g.boundary, n)
    sites = {"all_owners": np.ones(len(p.g.area), bool), **p.sites}
    for lo, hi in WINDOWS:
        plan = interval(s, lo, hi)
        plan.counts = steps[2 * lo : 2 * hi]
        initial = read_property(p, lo) if n == 1 else property_at(p, n, lo)
        before = digest(initial)
        trial = integrate(plan, initial, edge)
        ensure(digest(initial) == before, "initial state changed")
        actual = trial.supply - trial.loss
        ledger = s.residual[2 * lo : 2 * hi].sum(axis=0)
        difference = float(np.max(abs(actual - ledger) / plan.V[0]))
        ensure(difference < 1e-9, "different water inputs")
        results = {}
        for k, v in trial.states.items():
            v.summary["final_sha256"] = digest(v.active)
            results[k] = SimpleNamespace(final=collapse(v.active, sigma))
        ending = read_property(p, hi) if n == 1 else property_at(p, n, hi)
        target = read_property(p, hi)
        ensure(np.max(abs(collapse(ending, sigma) - target)) < 1e-10, "target changed")
        scores = assess(p, collapse(initial, sigma), results, target, hi)
        budgets = {k: totals(mask, n, trial) for k, mask in sites.items() if mask.any()}
        outputs.append(
            {
                "start": utc(p.times[lo]),
                "finish": utc(p.times[hi]),
                "hours": hi - lo,
                "initial_sha256": before,
                "target_sha256": digest(ending),
                "mean_target_sha256": digest(target),
                "pressure_relative": difference,
                "scores": scores,
                "budgets": budgets,
                "ledger": {k: v.summary for k, v in trial.states.items()},
            }
        )
        print(n, lo, hi, int(plan.counts.sum()), flush=True)
    return outputs


def run(p):
    multiple = stacked(p, momentum(p, 4), True)
    clocks = [clock(s) for s in (p, multiple)]
    steps = np.maximum(*clocks)
    groups = {}
    print("steps", steps.sum(), flush=True)
    for n, s in ((1, p), (4, multiple)):
        groups[str(n)] = analyze(p, s, steps, n)
    return {
        "fields": FIELDS,
        "counts": steps.tolist(),
        "footprints": {k: int(x.sum()) for k, x in p.sites.items() if x.any()},
        "windows": groups,
    }


if __name__ == "__main__":
    options = parser().parse_args()
    save(options.out, run(prepare(options)))
