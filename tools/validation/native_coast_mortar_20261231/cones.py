"""Enforce local vector bounds during the coupled pressure solve."""

from collections import Counter

import numpy as np
from hourly import populations
from lifting import Lifting, controls, lift, magnitude, outer, samples
from operators import face_data
from project import Rejected, project
from receipts import parser, require, sources
from scipy import sparse
from turn import combine_turn, diagnostics, model_turn, shear, target

from audit import save


class Bounds:
    def __init__(self, g, f, i, block, m, exact=False):
        self.g, self.f, self.block, self.m = g, f, block, m
        self.active = set()
        self.exact = exact
        self.ratio = 1e-6
        r = block.reach
        u, v, z = r.state[i]
        tri = r.mesh.tri
        depth = r.mesh.depth + z
        h = depth[tri]
        vel = np.stack((u[tri], v[tri]), axis=-1)
        self.speed_max = float(np.max(np.hypot(u, v)))
        self.grad = np.einsum("tni,tnj->tij", vel, block.grad)
        self.gradient_max = float(np.linalg.norm(self.grad, axis=(1, 2)).max())
        self.dh = np.einsum("tn,tnj->tj", h, block.grad)
        if exact:
            self.H = samples(h)
            self.momentum = controls(self.H[..., None] * samples(vel))
        self.hmin = h.min(1)
        self.edge = depth[g.parts[1].nodes].min(1)
        require(
            self.hmin.min() > 0 and self.speed_max > 0 and self.gradient_max > 0,
            "unsupported shelf",
        )

    def motion(self, step):
        transport = np.r_[step, 0.0]
        transport[self.g.pair] += self.m.F0 - self.f.coast
        out = self.block.sign * transport[self.block.incident]
        return np.einsum("tij,tj->ti", self.block.inv, out)

    def check(self, step):
        v = self.motion(step)
        x = self.block
        if self.exact:
            amp = (magnitude(v[:, None, :] + self.momentum) / (2 * self.speed_max * self.H)).ravel()
        else:
            amp = magnitude(v) / (self.speed_max * self.hmin)
        grad = self.grad - outer(v, self.dh) / (self.hmin**2)[:, None, None]
        slope = np.linalg.norm(grad, axis=(1, 2)) / (2 * self.gradient_max)
        jump = magnitude(v[x.first] - v[x.second]) / (self.speed_max * self.edge)
        added = False
        for kind, margins in (("speed", amp), ("gradient", slope), ("jump", jump)):
            require(np.isfinite(margins).all(), "nonfinite bound")
            for index in np.flatnonzero(margins > 1.0 - 0.5 * self.ratio):
                if (kind, index) in self.active:
                    raise Rejected("cone tolerance")
                self.active.add((kind, index))
                added = True
        return added

    def __call__(self, edges, scale, change):
        """Linear maps for each violated triangle, stacked in Lorentz cones."""
        offset = self.motion(change)
        block = self.block
        rows = []
        cols = []
        values = []
        target = []
        sizes = []
        for kind, j in sorted(self.active):
            if kind == "speed":
                if self.exact:
                    cell, pos = divmod(j, 6)
                    terms = [(cell, np.eye(2))]
                    radius = 2 * self.speed_max * self.H[cell, pos]
                    constant = self.momentum[cell, pos].copy()
                else:
                    terms = [(j, np.eye(2))]
                    radius = self.speed_max * self.hmin[j]
                    constant = np.zeros(2)
            elif kind == "gradient":
                D = -np.einsum("ij,k->ikj", np.eye(2), self.dh[j]).reshape(4, 2) / (
                    self.hmin[j] ** 2
                )
                terms = [(j, D)]
                radius = 2 * self.gradient_max
                constant = self.grad[j].ravel().copy()
            else:
                terms = [(block.first[j], np.eye(2)), (block.second[j], -np.eye(2))]
                radius = self.speed_max * self.edge[j]
                constant = np.zeros(2)
            start = len(target)
            for cell, R in terms:
                constant += R @ offset[cell]
                mat = (R @ block.inv[cell]) * block.sign[cell][None, :]
                nonzero = np.nonzero(mat)
                rows.extend(start + 1 + nonzero[0])
                cols.extend(block.incident[cell, nonzero[1]])
                values.extend(-mat[nonzero] / radius)
            target.append(1.0 - self.ratio)
            target.extend(constant / radius)
            sizes.append(len(constant) + 1)
        matrix = sparse.csr_matrix((values, (rows, cols)), shape=(len(target), self.g.n_edge))
        return matrix[:, edges] @ sparse.diags(scale), target, sizes


def solution(g, f, i, grids, alternative="fixed", exact=False):
    if shear(grids[0], i) < shear(grids[1], i):
        raise Rejected("different gradient ordering")
    m = model_turn(g, f, 1.0, relax=alternative != "fixed")
    if alternative in ("all", "quiet"):
        peak = 1.01 * max(abs(f.speed).max(), abs(f.coast_speed).max())
        movable = m.k > 0
        movable[g.pair] = False
        m.lo[movable] = (-f.x.net - peak * f.x.area)[movable]
        m.hi[movable] = (-f.x.net + peak * f.x.area)[movable]
        if alternative == "quiet":
            m.hi[grids[1].interior] = m.lo[grids[1].interior] = 0.0
    bounds = Bounds(g, f, i, grids[1], m, exact=exact)
    for iteration in range(25):
        step, status = project(g, m, bounds if iteration else None)
        if bounds.check(step):
            continue
        F = m.F0 + step[g.pair]
        F[abs(F) < 1e-8] = 0.0
        step[g.pair] = F - f.bay
        return F, step, {"iteration": iteration, "cones": len(bounds.active), "status": status}
    raise Rejected("cone limit")


def summarize(rows):
    result = combine_turn(rows)
    solved = [x for x in rows if "error" not in x]
    result.update(
        refined_hours=sum(q["iteration"] > 0 for q in solved),
        max_iterations=max((q["iteration"] for q in solved), default=0),
        max_cones=max((q["cones"] for q in solved), default=0),
        solver_status=dict(Counter(q["status"] for q in solved)),
        rejected_hours=[q["at"] for q in rows if not q.get("screen")],
    )
    return result


def run(g, limit=None):
    grids = Lifting(g, False), Lifting(g, True)
    rows = []
    for i in range(len(g.clock[:limit])):
        f = face_data(g, i)
        try:
            F, delta, info = solution(g, f, i, grids)
            q = target(g, f, i, F, 1.0, True)
            result = (
                lift(g, f, i, F, delta, grids, target_override=q)
                | info
                | diagnostics(g, f, F, delta)
            )
            result["screen"] &= bool(result["water"] and not result["forbidden"])
            rows.append(result | {"at": i})
        except Rejected as e:
            rows.append({"at": i, "error": str(e)})
        if i % 48 == 0 or not rows[-1].get("screen"):
            print(
                i, rows[-1].get("screen", rows[-1].get("error")), rows[-1].get("cones"), flush=True
            )
    return {mask: summarize(part) for mask, part in populations(rows, g).items()}


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {key: run(g, a.limit) for key, g in sources(a)})
