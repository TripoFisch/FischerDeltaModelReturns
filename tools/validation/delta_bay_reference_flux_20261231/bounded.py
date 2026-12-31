"""A convex split-flow solve. Both meshes use the same signed directional increment."""

import numpy as np
from face import div
from graph import WetGraph
from hydro import overview, record, scaled
from native import require
from scipy.sparse import diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve


def branch(v):
    """Resistance per signed m³/s, allowable decline and growth preserving direction."""
    impedance = div(v.e * v.ds[:, None], v.q**2)
    # Margin for float32 storage plus reversibility of later arithmetic.
    lower = v.q * (1.0e-6 - 1.0)
    upper = v.q * (v.cap - 1.0)
    require(np.all(upper >= 0), "inconsistent speed envelope")
    lower[:, 1], upper[:, 1] = -upper[:, 1].copy(), -lower[:, 1].copy()
    return impedance, lower, upper


def admissible(g, x, z):
    r, lo, hi = branch(x)
    s, lo2, hi2 = branch(z)
    r[g.pair] += s
    lo[g.pair] = np.maximum(lo[g.pair], lo2)
    hi[g.pair] = np.minimum(hi[g.pair], hi2)
    k = div(np.ones_like(r), r)
    k[lo >= hi] = 0.0
    return k, lo, hi


def solve(g, b, k):
    """Fix the arbitrary potential on any isolated balanced component."""
    A = (g.B @ diags(k) @ g.B.T).tocsc()
    n, r = connected_components(A, directed=False)
    outlets = np.bincount(r[g.owners[g.open]], weights=k[g.open], minlength=n)
    closed = np.flatnonzero(outlets == 0)
    if len(closed):
        residual = np.bincount(r, weights=b, minlength=n)
        if np.max(np.abs(residual[closed])) > 1.0e-9:
            return None
        gauge = np.zeros(g.count)
        for component in closed:
            gauge[np.argmax(r == component)] = 1.0
        A = A + diags(gauge)
    v = spsolve(A, b)
    require(np.isfinite(v).all(), "unresolved potential")
    return g.B.T @ v, v


def project(g, b, k, lo, hi, steps=24):
    """Minimize kinetic edit under cell balance, shared transport and branch limits."""
    u = solve(g, b, k.sum(1))
    require(u is not None, "no connected outlet")
    edge, p = u
    for j in range(steps):
        free = k * edge[:, None]
        flow = np.clip(free, lo, hi)
        rhs = b - g.B @ flow.sum(1)
        if np.max(abs(rhs)) <= 1e-8:
            return flow, j + 1
        active = (free > hi) | (free < lo)
        tangent = np.where(active, 0.0, k).sum(1)
        inc = solve(g, rhs, tangent)
        if inc is None:
            inc = solve(g, rhs, tangent + 1.0e-4 * k.sum(1))
            require(inc is not None, "no direction with open support")
        du, dp = inc
        # Adaptive step on a convex piecewise quadratic dual. The clipped
        # solution is accepted only after an unregularized balance check.
        scale = 1.0
        g0 = float(rhs @ dp)
        for _ in range(24):
            trial = edge + du * scale
            new = np.clip(k * trial[:, None], lo, hi)
            slope = float((b - g.B @ new.sum(1)) @ dp)
            if slope >= -0.5 * g0:
                break
            scale *= 0.5
        p += scale * dp
        edge += scale * du
    raise ValueError("no finite constrained route")


def factors(v, changes):
    signed = changes * np.array([1.0, -1.0])
    require(np.max(abs(signed[v.q == 0]), initial=0.0) < 1.0e-12, "unserved branch")
    ratio = 1.0 + div(signed, v.q)
    require(np.all(ratio > 0) and np.all(np.isfinite(ratio)), "new reversal")
    return ratio


def evaluate(g, x, z, inlet, c, b, changes):
    a, d = factors(x, changes), factors(z, changes[g.pair])
    return record(g, x, z, inlet, c, b, changes.sum(1), [scaled(x, a), scaled(z, d)])


def segment(g, i):
    x, z, inlet, c, b = g.read(i)
    k, lo, hi = admissible(g, x, z)
    transfer, n = project(g, b, k, lo, hi)
    original = evaluate(g, x, z, inlet, c, b, transfer)
    saved = transfer.astype("<f4").astype(float)
    new = evaluate(g, x, z, inlet, c, b, saved)
    new["iterations"] = n
    new["roundoff_m3_s"] = float(np.max(abs(saved - transfer)))
    new["before_storage"] = original["cell_max"]
    return new, saved


def run(g, indices, folder):
    reports = []
    for i in indices:
        try:
            entry, data = segment(g, i)
        except ValueError as e:
            print(i, "withheld", e, flush=True)
            reports.append({"at": i, "reason": str(e)})
            continue
        entry["at"] = i
        reports.append(entry)
        if folder is not None:
            np.save(folder / f"{i:03d}.npy", data.astype("<f4"), allow_pickle=False)
        if i % 24 == 0:
            print(i, entry["cell_max"], entry["relative_peak"], entry["iterations"], flush=True)
    accepted = [r for r in reports if "reason" not in r]
    result = overview(accepted) if accepted else {}
    result["withheld"] = [r for r in reports if "reason" in r]
    result["success"] = bool(accepted and result["pass"] and not result["withheld"])
    return result


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    from audit import save

    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--workspace", type=Path)
    p.add_argument("--steps", type=int, nargs="+")
    a = p.parse_args()
    m = WetGraph(a.source)
    report = run(m, a.steps or range(len(m.case.clock)), a.workspace)
    print(report)
    save(a.output, report)
