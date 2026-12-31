"""Two independent shape changes at the isolated January 3 failure."""

import clarabel
import numpy as np
from cones import Bounds
from edge_profile import trace
from lifting import Lifting, bern2, controls, lift, outer, samples
from operators import face_data
from project import project
from receipts import parser, require, sources
from scipy import sparse
from turn import model_turn, target

from audit import save, utc


def constraints(block, i, motion, derivative, selected):
    """Normalized speed, gradient and interior jump control vectors on locally modified cells."""
    c = block.reach
    tri = c.mesh.tri
    h = (c.mesh.depth + c.state[i, 2])[tri]
    vel = c.state[i, :2].T[tri]
    H = samples(h)
    speed = np.max(np.linalg.norm(vel, axis=-1))
    g = np.einsum("tni,tnj->tij", vel, block.grad)
    d = np.einsum("tn,tnj->tj", h, block.grad)
    vmax = np.max(np.linalg.norm(g, axis=(-2, -1)))
    cells = np.array(sorted(selected), int)
    moment = controls(samples(vel[cells]) * H[cells, :, None] + motion[cells])
    velocity = moment / (2 * speed * H[cells, :, None])
    num = (H[cells] ** 2)[..., None, None] * g[cells, None] + H[
        cells, ..., None, None
    ] * derivative[cells]
    num -= outer(motion[cells], d[cells, None])
    slope = controls(num) / (2 * vmax * controls(H[cells] ** 2)[..., None, None])
    picks = np.isin(block.first, cells) | np.isin(block.second, cells)
    left = (block.first[picks, None], block.left[picks])
    right = (block.second[picks, None], block.right[picks])
    jump = bern2(motion[left] - motion[right]) / (speed * H[left][..., None])
    return [*velocity.reshape(-1, 2), *slope.reshape(-1, 4), *jump.reshape(-1, 2)]


def adjust(evaluate, n):
    """Find minimum-norm local shape terms inside the original vector bounds."""
    zero = evaluate(np.zeros(n))
    base = np.concatenate([np.r_[1.0 - 1e-6, v] for v in zero])
    response = []
    for e in np.eye(n):
        initial = evaluate(e)
        values = np.concatenate([np.r_[1.0 - 1e-6, v] for v in initial])
        response.append(base - values)
    C = sparse.csc_matrix(np.column_stack(response))
    opts = clarabel.DefaultSettings()
    opts.verbose = False
    opts.max_threads = 1
    opts.tol_feas = opts.tol_gap_abs = opts.tol_gap_rel = 1e-10
    answer = clarabel.DefaultSolver(
        sparse.eye(n, format="csc"),
        np.zeros(n),
        C,
        base,
        [clarabel.SecondOrderConeT(len(v) + 1) for v in zero],
        opts,
    ).solve()
    return str(answer.status), np.asarray(answer.x)


def study(g, i):
    grids = Lifting(g, False), Lifting(g, True)
    block = grids[1]
    f = face_data(g, i)
    m = model_turn(g, f, 1.0)
    step, status = project(g, m)
    box = Bounds(g, f, i, block, m)
    box.check(step)
    F = m.F0 + step[g.pair]
    F[abs(F) < 1e-8] = 0.0
    step[g.pair] = F - f.bay
    start = target(g, f, i, F, 1.0, True)
    _, c, _, prior, _ = trace(g, f, i, F)
    cells = set()
    for kind, j in box.active:
        if kind == "jump":
            cells.update((block.first[j], block.second[j]))
        else:
            cells.add(j)
    endpoints = np.flatnonzero(np.isin(block.cells, list(cells)))
    require(len(endpoints) > 0, "no local opening")
    result = {
        "utc": utc(g.clock[i]),
        "cells": sorted(map(int, cells)),
        "faces": endpoints.tolist(),
        "response_status": status,
        "active": sorted((k, int(v)) for k, v in box.active),
    }
    for choice in ("uniform_velocity", "edge", "swirl", "both"):
        shift = []
        if choice in ("edge", "both"):
            shift = [(j, a) for j in endpoints for a in (0, 1)]
        circulation = sorted(cells) if choice in ("swirl", "both") else []

        def profile(coef, choice=choice, shift=shift, circulation=circulation):
            q = start.copy()
            if choice == "uniform_velocity":
                offset = (F - f.coast) / (c.L * c.h.mean(1))
                q[endpoints] = (prior + offset[:, None] * np.column_stack((c.h, c.h.mean(1))))[
                    endpoints
                ]
            for (j, a), val in zip(shift, coef[: len(shift)], strict=True):
                q[j, a] += val
                q[j, 2] -= 0.25 * val
            return q, dict(zip(circulation, coef[len(shift) :], strict=True))

        def evaluate(coef):
            q, w = profile(coef)
            motion, derivative, _ = block.vector(g, f, F, step, q - prior, interior=w)
            return constraints(block, i, motion, derivative, cells)

        n = len(shift) + len(circulation)
        status, coef = adjust(evaluate, n) if n else ("direct", np.zeros(0))
        if status not in ("Solved", "AlmostSolved", "direct"):
            result[choice] = {"screen": False, "status": status}
            continue
        q, w = profile(coef)
        r = lift(g, f, i, F, step, grids, target_override=q, interior=w)
        result[choice] = {
            "screen": r["screen"],
            "status": status,
            "profile": coef.tolist(),
            "jump": r["coast"]["jump"],
            "speed": r["coast"]["speed"],
            "slope": r["coast"]["slope"],
            "seam": r["seam"],
        }
    return result


if __name__ == "__main__":
    a = parser().parse_args()
    a.cycle = "first"
    save(a.output, {key: study(g, 74) for key, g in sources(a)})
