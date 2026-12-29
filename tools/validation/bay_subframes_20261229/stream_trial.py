"""Compare the global continuous lift to the withheld direct currents."""

from time import perf_counter
from unittest.mock import patch

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

import withheld
from hourly import port_flow
from smooth_graph import METHODS, compute
from subframe_data import WINDOW, case, mix, read, save, weights, write_private
from triangle_flux import Domain


def corrections(d, c, step):
    z = d.z
    normals = edge_normals(z, z.join.tolist())[:, 2:]
    ids = np.searchsorted(c.rows, WINDOW)
    a = c.a[ids]
    ambient = port_flow(
        z, normals, z.depth[None, :] + a @ c.m, np.einsum("ij,jnd->ind", a, c.base)
    )
    q = z.q[WINDOW]
    base, target, _frac = weights(step)

    def residual(all_rows):
        return all_rows[target] - mix(all_rows[base], step)

    return {"primary": residual(q), "with_tide": residual(q - ambient)}


def pointwise(d, vertex, method, unit, signal):
    # Examine just the added part. The old 25 openings do not impose an
    # independently known bank speed. Do not infer the total point direction.
    u = vertex[d.edges[d.joins], :, method, :]
    n = d.normal[d.joins] / d.width[d.joins, None]
    a, b = np.einsum("ed,evdj->vej", n, u)
    required = np.einsum("ed,edj->ej", n, unit[d.first[d.joins] // 3])
    middle = (6.0 * required - a - b) * 0.25
    target = signal @ required.T
    active = abs(target) > 1.0e-6
    result = {}
    for name, row in (("endpoint_a", a), ("endpoint_b", b), ("middle", middle)):
        y = signal @ row.T
        result[name] = {
            "count": int(active.sum()),
            "opposite": int(((y * target < 0) & active & (abs(y) > 1.0e-8)).sum()),
            "stationary": int(((abs(y) <= 1.0e-8) & active).sum()),
            "max_change_m2s": float(abs(y - target).max()),
        }
    return result


def run():
    z, m, c = case("original")
    d = Domain(z, c)
    base = read("budgets")["cases"]["original"]
    assert d.stats == base["domain"] and not len(d.missing)
    unit, port, _, _coverage = d.unit("geometry")
    t = perf_counter()
    output, vertex, integrity, residual = compute(d, unit)
    compute_s = perf_counter() - t
    print(
        "Output", output.shape, "time", compute_s, "row residual", residual, flush=True
    )
    results = {}
    fields = {
        "geometry": (unit, port),
        **{
            m: (np.ascontiguousarray(output[:, :, i, :]), port)
            for i, m in enumerate(METHODS)
        },
    }
    del output
    for step in (4, 16):
        methods = {}
        for clock, rates in corrections(d, c, step).items():
            max_l1 = float(abs(rates).sum(axis=1).max())
            report = {}
            for i, m in enumerate(METHODS):
                bounds = {k: v * max_l1 for k, v in integrity[m].items()}
                passed = (
                    max(bounds["flux"], bounds["divergence"]) < 1.0e-6
                    and max(2 * bounds["shared_trace"], bounds["bank"], bounds["spoke"])
                    < 1.0e-7
                )
                report[m] = {
                    "bounds": bounds,
                    "numerical": passed,
                    "profile": pointwise(d, vertex, i, unit, rates),
                }
            methods[clock] = {"max_l1": max_l1, "results": report}
        with patch.object(
            withheld,
            "write_private",
            lambda name, values: write_private("smooth-" + name, values),
        ):
            scored = withheld.compare(d, c, step, fields)
        truth = read("withheld")["records"][str(step)]["stats"]
        for mode in ("velocity", "transport", "tide", "geometry", "tide_geometry"):
            assert truth[mode] == scored["stats"][mode]
        print(
            "methods",
            step,
            [
                (
                    k,
                    scored["stats"]["tide_" + k]["domain"]["rms_ms"],
                    scored["stats"]["tide_" + k]["domain"]["max_ms"],
                )
                for k in METHODS
            ],
            flush=True,
        )
        results[str(step)] = {"metrics": methods, "paired": scored}
    return {
        "clock": "original",
        "unit": integrity,
        "matrix": residual,
        "seconds": compute_s,
        "records": results,
    }


if __name__ == "__main__":
    save("stream", run())
