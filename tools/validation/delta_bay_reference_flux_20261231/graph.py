"""Oriented wet triangles and exact directional face moments."""

from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from face import div
from native import SCALARS, reference, require
from reversal import reciprocal
from scipy import sparse

from audit import seam, subset


class Reach:
    def __init__(self, ed, key, clock, offset):
        self.mesh = g = ed.mesh[key]
        self.key = key
        self.xy = np.column_stack((g.x, g.y))
        self.centers = self.xy[g.tri].mean(1)
        edge = {}
        for cell, (x, y, z) in enumerate(g.tri):
            for i, j, k in ((x, y, z), (y, z, x), (z, x, y)):
                edge.setdefault(tuple(sorted((i, j))), []).append((cell, i, j, k))
        require({len(v) for v in edge.values()} == {1, 2}, "nonmanifold")
        self.inner = np.array([v[0] + (v[1][0],) for v in edge.values() if len(v) == 2], int)
        self.cuts = {
            k: np.array([edge[tuple(sorted(e))][0] for e in links], int)
            for k, links in g.edges.items()
        }
        for links in g.edges.values():
            require(all(len(edge[tuple(sorted(e))]) == 1 for e in links), "interior boundary")
        self.offset = offset
        self.count = len(g.tri)
        self.exterior = sum(len(v) == 1 for v in edge.values())
        self.walls = self.exterior - sum(len(q) for q in self.cuts.values())
        t, r = ed.water(key)
        tq, b = ed.series(key, SCALARS, "quality")
        t1, _, j = subset(clock, t)
        t2, _, k = subset(clock, tq)
        require(
            np.array_equal(t1, clock) and np.array_equal(t2, clock),
            "incomplete water or scalar support",
        )
        self.state = r[j].astype(float)
        self.quality = b[k, :, 0].astype(float)
        self.state.setflags(write=False)
        self.quality.setflags(write=False)

    def faces(self, rows, direction=1):
        owner, i, j, k = rows[:, :4].T
        va, vb = self.xy[i], self.xy[j]
        middle = (va + vb) * 0.5
        ds = np.linalg.norm(middle - self.centers[owner], axis=1)
        n = np.column_stack((vb[:, 1] - va[:, 1], va[:, 0] - vb[:, 0]))
        L = np.linalg.norm(n, axis=1)
        n *= (np.where(np.sum(n * (self.xy[k] - va), axis=1) > 0, -direction, direction) / L)[
            :, None
        ]
        links = np.full(len(owner), -1, dtype=int)
        if rows.shape[1] == 5:
            links = rows[:, 4] + self.offset
            ds += np.linalg.norm(middle - self.centers[rows[:, 4]], axis=1)
        return SimpleNamespace(
            grid=self,
            owner=owner + self.offset,
            neighbor=links,
            ds=ds,
            L=L,
            nodes=np.stack((i, j), axis=1),
            nx=n[:, 0, None],
            ny=n[:, 1, None],
        )


@dataclass
class Frame:
    L: np.ndarray
    ds: np.ndarray
    h: np.ndarray
    n: np.ndarray
    tan: np.ndarray
    salt: np.ndarray
    temp: np.ndarray

    def flip(self, mask):
        for v in (self.h, self.n, self.tan, self.salt, self.temp):
            v[mask] = v[mask, ::-1]
        return self


def frame(block, j):
    g = block.grid
    a = block.nodes
    vx, vy, h = g.state[j][:, a]
    salt, temp = g.quality[j][:, a]
    return Frame(
        block.L,
        block.ds,
        h + g.mesh.depth[a],
        block.nx * vx + block.ny * vy,
        block.ny * vx - block.nx * vy,
        salt,
        temp,
    )


def combine(items):
    return Frame(*(np.concatenate([getattr(x, k) for x in items]) for k in Frame.__annotations__))


def interval(field):
    """Wet or positive part of a linear field over [0,1]."""
    a, b = field.T
    t = div(a, a - b)
    return np.where(a > 0, 0.0, np.where(b > 0, t, 1.0)), np.where(
        b > 0, 1.0, np.where(a > 0, t, 0.0)
    )


def lerp(x, s):
    return (1 - s) * x[:, 0] + s * x[:, 1]


def moments(f, maxspeed):
    """Integrate by split two-point Gauss. Products are cubic at most on each sign interval."""
    require(np.isfinite(f.n).all() and np.isfinite(f.h).all(), "invalid wet inputs")
    lo, hi = interval(f.h)
    area = 0.5 * f.L * np.maximum(hi - lo, 0.0) * (lerp(f.h, lo) + lerp(f.h, hi))
    support = area > 0
    require(np.all(area >= 0), "area")
    speed = np.hypot(f.n, f.tan)
    limit = np.sqrt(np.maximum(0, maxspeed**2 - f.tan**2))
    out = SimpleNamespace(
        area=area, wet=support, n=f.n, tan=f.tan, h=f.h, peak=speed.max(1), ds=f.ds
    )
    out.transverse = np.zeros(len(f.L))
    pieces = []
    for sign in (1.0, -1.0):
        vel = sign * f.n
        left, right = interval(vel)
        a, b = np.maximum(left, lo), np.minimum(right, hi)
        width = np.maximum(0, b - a)
        center = 0.5 * (a + b)
        q = e = s = t = 0.0
        for point in (-1 / np.sqrt(3), 1 / np.sqrt(3)):
            pos = center + point * width * 0.5
            weight = 0.5 * f.L * width * lerp(f.h, pos)
            x = lerp(vel, pos)
            mass = x * weight
            q = q + mass
            e = e + x * mass
            s = s + mass * lerp(f.salt, pos)
            t = t + mass * lerp(f.temp, pos)
            out.transverse += weight * lerp(f.tan, pos) ** 2
        cap = np.min(np.where(vel > 0, div(limit, vel, 1.0), np.inf), axis=1)
        require(
            (q >= 0).all() and (e >= 0).all() and np.isfinite(s).all() and np.isfinite(t).all(),
            "invalid directional moment",
        )
        pieces.append((q, e, s, t, np.where(q > 0, cap, 1.0)))
    out.q, out.e, out.salt, out.temp, out.cap = [
        np.column_stack(x) for x in zip(*pieces, strict=True)
    ]
    out.net = out.q[:, 0] - out.q[:, 1]
    out.kinetic = out.e.sum(1) + out.transverse
    return out


class WetGraph:
    def __init__(self, source):
        ed, self.case = reference(source)
        self.case.lock()
        self.inflow = reciprocal(self.case)
        require(not self.inflow.rejected.any(), "unsupported reference mouth")
        self.bay = b = Reach(ed, "bay", self.case.clock, 0)
        self.coast = c = Reach(ed, "coast", self.case.clock, b.count)
        self.count = b.count + c.count
        self.inlet = b.faces(b.cuts["delta"], direction=-1)
        order, _ = seam(b.mesh, c.mesh, ed.reaches["coast"]["join_correction"]["segment_m"])
        self.join = b.faces(b.cuts["coast"][order])
        self.receive = c.faces(c.cuts["bay"], direction=-1)
        self.join.neighbor = self.receive.owner
        a, z = b.xy[self.join.nodes], c.xy[self.receive.nodes]
        self.swap = np.any(a[:, 0] != z[:, 0], axis=1)
        z[self.swap] = z[self.swap, ::-1]
        require(np.array_equal(a, z), "unpaired ends")
        self.ocean = c.faces(c.cuts["open"])
        self.parts = [b.faces(b.inner), c.faces(c.inner), self.join, self.ocean]
        self.n_edge = sum(len(k.L) for k in self.parts)
        n = len(self.join.L)
        i = len(self.ocean.L)
        self.pair = slice(self.n_edge - n - i, self.n_edge - i)
        self.open = slice(self.n_edge - i, self.n_edge)
        self.owners = np.concatenate([x.owner for x in self.parts])
        self.neighbors = np.concatenate([x.neighbor for x in self.parts])
        linked = self.neighbors >= 0
        edges = np.arange(self.n_edge)
        self.B = sparse.csr_matrix(
            (
                np.r_[np.ones(self.n_edge), -np.ones(linked.sum())],
                (np.r_[self.owners, self.neighbors[linked]], np.r_[edges, edges[linked]]),
            ),
            shape=(self.count, self.n_edge),
        )
        self.cap = 1.01 * np.maximum(
            *[np.hypot(g.state[:, 0], g.state[:, 1]).max(1) for g in (b, c)]
        )

    def read(self, i):
        x = moments(combine([frame(p, i) for p in self.parts]), self.cap[i])
        z = moments(frame(self.receive, i).flip(self.swap), self.cap[i])
        inlet = moments(frame(self.inlet, i), self.cap[i])
        up = self.inflow.up[i, self.case.ids]
        down = self.inflow.down[i, self.case.ids]
        gain = np.stack((up, down), axis=1)
        change = inlet.q * (gain - 1)
        terminal = inlet.q * gain
        match = np.bincount(
            self.case.ids, terminal[:, 0] - terminal[:, 1], minlength=len(self.case.labels)
        )
        require(np.max(abs(match - self.case.target[i])) < 1.0e-7, "inlet mismatch")
        source = np.bincount(self.inlet.owner, change[:, 0] - change[:, 1], minlength=self.count)
        return x, z, inlet, change, source
