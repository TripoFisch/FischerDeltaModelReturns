"""Layered transfer and its depth mean on the same concentration starts."""

from time import perf_counter
from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save, utc
from layers import collapse, momentum, property_at, stacked
from march_inputs import FIELDS, parser, prepare, read_property
from transport_check import WINDOWS, assess, digest
from transport_steps import METHODS, evolve, interval


def stacked_score(p, s, initial, results, expected, stop):
    trials = {"hold": initial, **{key: r.final for key, r in results.items()}}
    n = len(s.sigma)
    values = {}
    for key in (
        "san_pablo",
        "transfer",
        "basin_suisun",
        "basin_south",
        "bay_all",
        "bay_all_inside",
    ):
        m = np.tile(p.sites[key], n)
        area = s.V[2 * stop, m]
        entry = {}
        for j, name in enumerate(FIELDS):
            entry[name] = {
                k: float(np.sqrt(np.average((c[j, m] - expected[j, m]) ** 2, weights=area)))
                for k, c in trials.items()
            }
        values[key] = entry
    return values


def test(p, s, methods, balanced):
    rows = []
    n = len(s.sigma)
    for start, stop in WINDOWS:
        plan = interval(s, start, stop)
        initial = property_at(p, n, start)
        first = digest(initial)
        before = collapse(initial, s.sigma)
        ensure(np.max(abs(before - read_property(p, start))) < 1.0e-10, "different depth means")
        results = {}
        for method in methods:
            tic = perf_counter()
            value = evolve(plan, initial, method, balanced=balanced)
            print(s.info["active"], start, stop, method, round(perf_counter() - tic, 2), flush=True)
            known = s.residual[2 * start : 2 * stop].sum(0)
            difference = float(np.max(abs(value.other_water - known) / plan.V[0]))
            ensure(difference < 1e-9, "different layer ledger")
            value.summary["water_relative"] = difference
            value.summary["final_sha256"] = digest(value.final)
            results[method] = value
        ensure(digest(initial) == first, "input changed")
        target = property_at(p, n, stop)
        after = collapse(target, s.sigma)
        ensure(np.max(abs(after - read_property(p, stop))) < 1.0e-10, "different target means")
        fields = stacked_score(p, s, initial, results, target, stop)
        projected = {
            k: SimpleNamespace(final=collapse(v.final, s.sigma)) for k, v in results.items()
        }
        columns = assess(p, before, projected, after, stop)
        rows.append(
            {
                "start": utc(p.times[start]),
                "finish": utc(p.times[stop]),
                "hours": stop - start,
                "initial_sha256": first,
                "target_sha256": digest(target),
                "scores": columns,
                "layer_rms": fields,
                "ledger": {k: v.summary for k, v in results.items()},
            }
        )
    return {"fields": FIELDS, "info": s.info, "balanced": balanced, "windows": rows}


def report(p, n, balanced=False):
    source = momentum(p, n)
    runs = {}
    for key, active in (("independent", False), ("vertical", True)):
        # Paired rates are the strictest clock. Use that bound for both treatments.
        s = stacked(p, source, active)
        if not active:
            full = stacked(p, source, True)
            ensure(np.all(s.counts <= full.counts), "cross-layer clock")
            s.counts = full.counts
            s.info["matched_steps"] = int(s.counts.sum())
            del full
        methods = METHODS if active and n == 2 else ("net", "net_limited")
        runs[key] = test(p, s, methods, balanced)
    return runs


if __name__ == "__main__":
    cli = parser()
    cli.add_argument("--layers", type=int, required=True, choices=[2, 4])
    cli.add_argument("--balanced", action="store_true")
    a = cli.parse_args()
    save(a.out, report(prepare(a), a.layers, a.balanced))
