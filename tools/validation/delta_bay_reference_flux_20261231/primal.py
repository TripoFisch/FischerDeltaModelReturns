"""Independent signed-flux quadratic problem on the wet dual graph."""

import clarabel
import numpy as np
from bounded import admissible, div, evaluate
from native import require
from scipy import sparse


def primal(g, b, k, lo, hi, proof=None):
    row, col = np.nonzero((k > 0) & (hi > lo))
    scale = np.sqrt(k[row, col])
    n = len(row)
    balance = g.B[:, row] @ sparse.diags(scale)
    identity = sparse.eye(n, format="csc")
    A = sparse.vstack((balance, identity, -identity), format="csc")
    rhs = np.r_[b, hi[row, col] / scale, -lo[row, col] / scale]
    cones = [clarabel.ZeroConeT(g.count), clarabel.NonnegativeConeT(2 * n)]
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.max_threads = 1
    settings.tol_feas = settings.tol_gap_abs = settings.tol_gap_rel = 1e-9
    answer = clarabel.DefaultSolver(identity, np.zeros(n), A, rhs, cones, settings).solve()
    if str(answer.status) not in ("Solved", "AlmostSolved"):
        if proof is not None:
            proof.extend(answer.z[: g.count])
        raise ValueError(str(answer.status))
    q = np.zeros_like(k)
    q[row, col] = np.asarray(answer.x) * scale
    q = np.clip(q, lo, hi)
    require(np.max(abs(g.B @ q.sum(1) - b)) < 1e-5, "residual after feasibility check")
    return q


def cap(g, x, z, lo, hi, ceiling):
    """Bound each branch change independently at its fastest exposed endpoint."""

    def capacity(f):
        positive = np.maximum(f.n.max(1), 0.0)
        negative = np.maximum(-f.n.min(1), 0.0)
        return div(f.q, np.stack((positive, negative), axis=1))

    radius = capacity(x)
    radius[g.pair] = np.minimum(radius[g.pair], capacity(z))
    low, high = np.maximum(lo, -ceiling * radius), np.minimum(hi, ceiling * radius)
    return low, high


def inlet_limit(f, change):
    return float(
        np.max(
            abs(div(change, f.q))
            * np.column_stack((np.maximum(f.n.max(1), 0.0), np.maximum(-f.n.min(1), 0.0)))
        )
    )


def test(g, i):
    x, z, h, c, b = g.read(i)
    k, low, high = admissible(g, x, z)
    limit = inlet_limit(h, c)
    reports = {}
    for mode in ("unrestricted", "bounded"):
        lo, hi = (low, high) if mode == "unrestricted" else cap(g, x, z, low, high, limit)
        try:
            q = primal(g, b, k, lo, hi)
            result = evaluate(g, x, z, h, c, b, q)
            reports[mode] = {
                "bound": limit,
                "displacement": result["max_normal_displacement"],
                "residual": result["cell_max"],
            }
        except ValueError as exc:
            reports[mode] = {"bound": limit, "withheld": str(exc)}
    return reports


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    from graph import WetGraph

    from audit import save

    p = argparse.ArgumentParser()
    for k in ("source", "prior", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    previous = json.loads(a.prior.read_text())
    graph = WetGraph(a.source)
    summary = {}
    for sample in previous["withheld"]:
        index = sample["at"]
        summary[index] = test(graph, index)
        print(index, summary[index], flush=True)
    save(a.output, summary)
