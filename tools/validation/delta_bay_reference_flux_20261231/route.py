"""Time-dependent one-way exceptions and conservative bounded routing."""

import argparse
from pathlib import Path

import numpy as np
from bounded import admissible, overview, project, record, scaled
from bridges import inventory
from face import div
from graph import WetGraph
from native import require
from primal import cap, inlet_limit

from audit import save


def bridges(g):
    _, cuts = inventory(g)
    required = [{} for _ in g.case.clock]
    for edge, cut in cuts.items():
        for i in np.flatnonzero(cut.sign):
            require(cut.phase[i], "unsupported phase")
            required[i][edge] = float(cut.forcing[i])
    return required


def ratios(v, t, permit=None):
    signed = t * np.array([1.0, -1.0])
    require(np.max(abs(signed[v.q == 0]), initial=0.0) < 1e-9, "absent direction")
    result = 1 + div(signed, v.q)
    affected = np.flatnonzero(np.any(result <= 0, axis=1))
    require(set(affected) == set(permit or {}), "unsupported reversal")
    return result


def check(g, x, z, inlet, c, b, t, events):
    primary, secondary = ratios(x, t, events), ratios(z, t[g.pair])
    r = record(g, x, z, inlet, c, b, t.sum(1), [scaled(x, primary), scaled(z, secondary)])
    require(r["opposed"] == len(events), "unexpected turn")
    r["permitted_turns"] = r["opposed"]
    r["opposed"] = 0
    r["inlet_peak_change"] = inlet_limit(inlet, c)
    return r


def solve_hour(g, x, z, inlet, c, b, events, method):
    k, lo, hi = admissible(g, x, z)
    limit = inlet_limit(inlet, c)
    store = np.zeros_like(k)
    if method == "fragile":
        # A control retaining the smallest currents. A topologically required
        # reversal is handled separately as a forced tide change.
        keep = np.max(abs(x.n), axis=1) >= limit
        keep[g.pair] &= np.max(abs(z.n), axis=1) >= limit
        k[~keep] = 0.0
    if method == "capped":
        lo, hi = cap(g, x, z, lo, hi, limit)
    for e, q in events.items():
        require(x.q[e].min() == 0 and x.net[e] * (x.net[e] + q) < 0, "invalid reversal")
        store[e, np.argmax(x.q[e])] = q
        k[e] = 0.0
    f, j = project(g, b - g.B @ store.sum(1), k, lo, hi)
    return f + store, j


def run(g, indices, folder, method):
    proof = bridges(g)
    if method == "capped":
        from boundaries import lower

        inlet_bounds, required, *_ = lower(g, inventory(g)[1])
    logs = []
    withheld = []
    for i in indices:
        if method == "capped" and required[i] > inlet_bounds[i] + 1.0e-9:
            withheld.append({"at": i, "reason": "proven one-edge limit"})
            continue
        x, z, inlet, c, b = g.read(i)
        events = proof[i]
        try:
            f, n = solve_hour(g, x, z, inlet, c, b, events, method)
            prior = check(g, x, z, inlet, c, b, f, events)
            encoded = f.astype("<f4")
            after = encoded.astype(float)
            r = check(g, x, z, inlet, c, b, after, events)
        except ValueError as err:
            withheld.append({"at": i, "reason": str(err)})
            continue
        r.update(
            at=i,
            iterations=n,
            roundoff_m3_s=float(abs(after - f).max()),
            before_storage=prior["cell_max"],
            relative_pressure=r["max_normal_displacement"] / r["inlet_peak_change"],
        )
        logs.append(r)
        if folder is not None:
            with (folder / f"{i:03d}.npy").open("xb") as out:
                np.save(out, encoded, allow_pickle=False)
        if i % 48 == 0:
            print(method, i, r["cell_max"], r["relative_pressure"], n, flush=True)
    out = overview(logs) if logs else {}
    out["withheld"] = withheld
    out["method"] = method
    out["success"] = bool(logs and out["pass"] and not withheld)
    if logs:
        out["conditional_reversals"] = sum(r["permitted_turns"] for r in logs)
        out["hourly_cap_failures"] = [r["at"] for r in logs if r["relative_peak"] > 1.01]
        out["pressure_cap_failures"] = [r["at"] for r in logs if r["relative_pressure"] > 1.00001]
        out["max_pressure_ratio"] = max(r["relative_pressure"] for r in logs)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("method", choices=("phase", "capped", "fragile"))
    p.add_argument("--workspace", type=Path)
    p.add_argument("--steps", type=int, nargs="+")
    args = p.parse_args()
    graph = WetGraph(args.source)
    save(
        args.output,
        run(graph, args.steps or range(len(graph.case.clock)), args.workspace, args.method),
    )
