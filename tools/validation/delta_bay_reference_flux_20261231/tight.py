"""Least local normal-speed change consistent with all wet-cell constraints."""

import argparse
from pathlib import Path

import clarabel
import numpy as np
from bounded import admissible, overview, project
from graph import WetGraph
from native import require
from primal import cap, primal
from reach_storage import transient_plan
from route import check
from scipy import sparse

from audit import save


def minimum_cut(g, b, k, lo, hi, x, z):
    """A minimax LP on the remaining directional capacities, independent of the dual solver."""
    row, col = np.nonzero((k > 0) & (lo < hi))
    weight = np.sqrt(k[row, col])
    n = len(row)
    _, v = cap(g, x, z, -np.full_like(k, np.inf), np.full_like(k, np.inf), 1.0)
    velocity = v[row, col] / weight
    balance = sparse.hstack((g.B[:, row] @ sparse.diags(weight), sparse.csc_matrix((g.count, 1))))
    I = sparse.eye(n, format="csc")
    block = sparse.hstack((I, sparse.csc_matrix((n, 1))))
    cone = sparse.vstack(
        (sparse.hstack((I, -velocity[:, None])), sparse.hstack((-I, -velocity[:, None])))
    )
    A = sparse.vstack((balance, block, -block, cone), format="csc")
    rhs = np.r_[b, hi[row, col] / weight, -lo[row, col] / weight, np.zeros(2 * n)]
    opts = clarabel.DefaultSettings()
    opts.max_threads = 1
    opts.verbose = False
    opts.tol_feas = opts.tol_gap_abs = opts.tol_gap_rel = 1e-9
    answer = clarabel.DefaultSolver(
        sparse.csc_matrix((n + 1, n + 1)),
        np.r_[np.zeros(n), 1.0],
        A,
        rhs,
        [clarabel.ZeroConeT(g.count), clarabel.NonnegativeConeT(4 * n)],
        opts,
    ).solve()
    require(str(answer.status) in ("Solved", "AlmostSolved"), "LP " + str(answer.status))
    return float(answer.x[-1])


def impose(x, events, k):
    fixed = np.zeros_like(k)
    for edge, demand in events.items():
        scale = demand / x.net[edge]
        require(scale < -1.0, "inconsistent net direction")
        fixed[edge] = x.q[edge] * np.array([scale, -scale])
        k[edge] = 0.0
    return fixed


def one(g, i, storage, events, lower):
    x, z, h, c, b = g.read(i)
    b -= storage
    k, lo, hi = admissible(g, x, z)
    fixed = impose(x, events, k)
    rhs = b - g.B @ fixed.sum(1)
    limit = lower * (1.0 + 2.0e-6)
    a, d = cap(g, x, z, lo, hi, limit)
    status = "dual"
    try:
        candidate, steps = project(g, rhs, k, a, d, steps=8)
    except ValueError:
        bound = minimum_cut(g, rhs, k, lo, hi, x, z)
        limit = max(lower, bound) * (1.0 + 5.0e-6)
        status = "primal"
        a, d = cap(g, x, z, lo, hi, limit)
        candidate = primal(g, rhs, k, a, d)
        steps = 0
    f = candidate + fixed
    before = check(g, x, z, h, c, b, f, events)
    saved = f.astype("<f4")
    actual = saved.astype(float)
    r = check(g, x, z, h, c, b, actual, events)
    r.update(
        at=i,
        iterations=steps,
        roundoff_m3_s=float(abs(actual - f).max()),
        method=status,
        lower=float(lower),
        limit=float(limit),
        original_residual_m3_s=before["cell_max"],
        pressure_ratio=float(r["max_normal_displacement"] / r["inlet_peak_change"]),
    )
    require(r["max_normal_displacement"] < limit + 1.0e-6, "violated local speed envelope")
    return saved, r


def execute(source, folder, indices):
    g = WetGraph(source)
    stage, events, limit, check_stage = transient_plan(g)
    require(check_stage["capacity_pass"], "uncertified reach capacity")
    logs = []
    rejected = []
    for i in indices:
        try:
            f, entry = one(g, i, stage[i], events[i], limit[i])
        except ValueError as error:
            print(i, "withheld", error, flush=True)
            rejected.append({"at": i, "reason": str(error)})
            continue
        if folder is not None:
            with (folder / f"{i:03d}.npy").open("xb") as w:
                np.save(w, f, allow_pickle=False)
        logs.append(entry)
        if i % 48 == 0 or entry["method"] == "primal":
            print(i, entry["method"], entry["limit"], entry["max_normal_displacement"], flush=True)
    result = overview(logs) if logs else {}
    result["withheld"] = rejected
    if logs:
        result.update(
            lp_hours=[r["at"] for r in logs if r["method"] == "primal"],
            turns=sum(r["permitted_turns"] for r in logs),
            pressure_failures=int(sum(r["pressure_ratio"] > 1.00001 for r in logs)),
            time_limit_failures=[r["at"] for r in logs if r["relative_peak"] > 1.01],
            max_allowed_change_m_s=max(r["limit"] for r in logs),
            max_change_ratio=max(r["pressure_ratio"] for r in logs),
            max_original_residual_m3_s=max(r["original_residual_m3_s"] for r in logs),
        )
    result["conditional_pass"] = bool(
        logs
        and result["pass"]
        and not rejected
        and not result["time_limit_failures"]
        and result["maximum_hourly_energy_ratio"] <= 1.01
    )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--workspace", type=Path)
    p.add_argument("--steps", nargs="+", type=int, default=range(336))
    a = p.parse_args()
    save(a.output, execute(a.source, a.workspace, a.steps))
