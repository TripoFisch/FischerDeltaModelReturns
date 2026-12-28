"""Conservative six-stream reach model for a full-network transport experiment.

Lanes run from right to left looking along the original directed channel.
Surface lanes 0:3 sit over bed lanes 3:6. A positive signed turn bends
left. Its surface current therefore runs right in these fixed coordinates,
regardless of whether the tide is flooding or ebbing.
"""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
VON_KARMAN = 0.4
POWER = 7.0
FACTOR = 3 / VON_KARMAN**2 * (0.5 - 1 / POWER)
SITES = {"river": ("OBI", "OH4", "EMM"), "marsh": ("FFFC1", "RYEC1")}


def profile(record, datum, partition):
    # Derive typical cross-stream fractions, not an absolute water volume.
    # A constant profile along a reach avoids making water at the interfaces.
    valid = [s for s in record[str(datum)]["transects"] if s]
    assert len(valid) >= 15

    def share(k):
        a = np.median([r[k] for r in valid], axis=0)
        return a / a.sum()

    areas = np.tile(share("area") / 2, 2)
    lower = 0.5 ** (1 + 1 / POWER)
    rates = np.r_[1 - lower, lower][:, None] * share("conveyance")
    return (
        areas,
        areas if partition else rates.ravel(),
        np.median([r["width"] for r in valid]),
    )


def adapted(old, eq, u, depth, dx, dt):
    """Backward upwind transport and local relaxation of signed intensity.

    No imposed inflow circulation. Counter-clockwise force is defined in
    map axes. An advected signal can enter the opposite turn before decaying.
    """
    distance = (POWER - 1) * depth / (2 * VON_KARMAN**2)
    f = np.abs(u) * dt
    a = f / dx
    b = f / distance
    # Solve the tridiagonal system. Converging flow can come from both
    # sides of a zero crossing. Each row is strictly diagonally dominant.
    system = np.diag(1 + a + b)
    idx = np.arange(len(old) - 1)
    system[idx + 1, idx] = -np.where(u[1:] > 0, a[1:], 0)
    system[idx, idx + 1] = -np.where(u[:-1] < 0, a[:-1], 0)
    return np.linalg.solve(system, old + b * eq)


def circulation(v, concentration, dx, width, depth, friction, intensity, dt):
    """Vertical turbulence, transverse mixing and closed circulation loops.

    The generator acts on concentrations. Its rows sum to zero, and its
    volume-weighted columns sum to zero. Backward Euler keeps it positive
    even when a narrow lane exchanges several volumes in one hydraulic step.
    """
    n = len(v)
    rates = np.zeros((n, 6, 6))
    # Two half-depth layers. Mid-depth vertical diffusivity k*u*H/4.
    vertical = VON_KARMAN * friction / 2 * dx * width / 3
    horizontal = 0.15 * friction * depth * (depth / 2) * dx / (width / 3)
    # Linear velocity profile from bed to surface. Upper-half mean
    # transverse velocity is half of the surface value.
    loop = FACTOR * intensity * 0.25 * depth * dx
    for j in range(3):
        rates[:, j, j + 3] = rates[:, j + 3, j] = vertical

    for j in (0, 1, 3, 4):
        rates[:, j, j + 1] = rates[:, j + 1, j] = horizontal
    ring = np.array([2, 1, 0, 3, 4, 5])
    nxt = np.roll(ring, -1)
    rates[:, nxt, ring] += np.maximum(loop, 0)[:, None]
    rates[:, ring, nxt] += np.maximum(-loop, 0)[:, None]
    system = -rates * dt / v[:, :, None]
    k = np.arange(6)
    system[:, k, k] = 1 - system.sum(axis=2)
    return np.linalg.solve(system, concentration[:, :, None])[:, :, 0]


class Lanes:
    """Reuse the native axial advection, junctions and dispersion.

    Appending branches keeps original channel/cell and opening numbers.
    Downstream port numbers move and must be remapped. Construct after
    restart checks, just before passing the first step to transport.
    """

    def __init__(self, tr, g, area, mode, datum=1):
        assert mode in ("partition", "depth", "instant", "memory")
        self.tr = tr
        self.old = tr.net
        self.step = tr.step
        self.read = tr.at
        self.mode = mode
        self.active = False
        tr.step = self.advance
        tr.at = self.sample
        data = json.loads((ROOT / "sections.json").read_bytes())
        self.rows = {}
        self.peak = 0.0
        self.worst = 0.0
        self.mapping = {}
        for i, name in enumerate(SITES[area]):
            r = data[name]
            j = g.channel_ids.index(r["1"]["channel"])
            idx = np.r_[j, len(self.old.n) + i * 5 + np.arange(5)]
            a, k, width = profile(r, datum, mode == "partition")
            turns = np.array(r["curvature"])
            n = int(self.old.n[j])
            # Average curvature over the cell rather than sampling the apex.
            bins = np.linspace(0, len(turns) - 1, n + 1)
            angle = np.interp(bins, np.arange(len(turns)), turns.cumsum())
            curvature = np.diff(angle) / np.diff(bins)
            self.rows[j] = (idx, a, k, width, curvature, np.zeros(n), r["n"])
            self.mapping[name] = j

    def activate(self):
        tr, net = self.tr, self.old
        count = len(net.n)
        extra = np.repeat(list(self.rows), 5)

        def expand(x):
            return np.r_[x, x[extra]]

        new = replace(
            net,
            up=expand(net.up),
            down=expand(net.down),
            length=expand(net.length),
            dispersion=expand(net.dispersion),
        )

        def port(j):
            assert j % count not in self.rows
            return j if j < count else j + len(extra)

        if tr.split is not None:
            tr.split.ports = tuple(map(port, tr.split.ports))
            assert tuple(new.end_cell[list(tr.split.ports[1:])]) == tr.split.cells
        if tr.tidal_return is not None:
            p = tr.tidal_return
            p.branch, p.approach = port(p.branch), port(p.approach)
            p.receivers = new.end_cell
            assert p.host not in self.rows
        assert not tr.variance
        # Cell shares at restart and end of every step sum to one.
        before = tr.mass()
        tr.net = new
        self.parts = {}
        tr.v = np.pad(tr.v, (0, new.cells - net.cells))
        tr.c = np.pad(tr.c, (0, new.cells - net.cells))

        for j, (idx, a, *_) in self.rows.items():
            c = new.first[idx] + np.arange(net.n[j])[:, None]
            tr.v[c] = tr.v[c[:, 0], None] * a
            tr.c[c] = tr.c[c[:, 0], None]
            self.parts[j] = c
        assert abs(tr.mass() - before) < 1e-12 * before
        self.active = True

    def advance(self, w):
        if not self.active:
            self.activate()
        n = len(self.rows) * 5
        v = np.pad(np.array(w.volume, float), (0, n))
        q = np.pad(np.array(w.q_end, float), ((0, n), (0, 0)))
        for j, (idx, a, k, *_) in self.rows.items():
            # Carry storage change in proportion to area. Carry the
            # throughflow in proportion to conveyance. Both end flows
            # and the volume change of each strip are then consistent.
            mid = q[j].mean()
            v[idx] = v[j] * a
            q[idx] = a[:, None] * (q[j] - mid) + k[:, None] * mid
            assert np.max(abs(q[idx].sum(axis=0) - w.q_end[j])) < 1.0e-8
            assert abs(v[idx].sum() - w.volume[j]) < 1.0e-7
        count = self.step(replace(w, q_end=q, volume=v))
        if self.mode != "partition":
            for j, (_, a, _, width, turns, old, manning) in self.rows.items():
                c = self.parts[j]
                n = len(old)
                dx = self.old.length[j] / n
                cells = self.tr.v[c]
                section = cells.sum(axis=1) / dx
                depth = section / width
                u0, u1 = w.q_end[j]
                u = (float(u0) + (float(u1) - u0) * (np.arange(n) + 0.5) / n) / section
                # Use a radius floor of ten depths for the weak-curvature
                # closure. I = H |U| / R. Keep sign on the fixed map axis.
                eq = np.abs(u) * np.clip(depth * turns, -0.1, 0.1)
                if self.mode == "memory":
                    old[:] = adapted(old, eq, u, depth, dx, w.dt)
                elif self.mode == "instant":
                    old[:] = eq
                self.peak = max(self.peak, float(np.max(abs(old))) * FACTOR)
                speed = np.sqrt(9.81) * manning * np.abs(u) * depth ** (-1 / 6)
                before = self.tr.c[c]
                after = circulation(cells, before, dx, width, depth, speed, old, w.dt)
                drift = np.abs(((after - before) * cells).sum(1)) / np.maximum(
                    1, (before * cells).sum(1)
                )
                self.worst = max(self.worst, float(drift.max()))
                assert (
                    np.isfinite(after).all() and after.min() >= 0 and self.worst < 1e-10
                )
                self.tr.c[c] = after
        return count

    def sample(self, j, x, **kw):
        if self.active and j in self.rows:
            idx, area, *_ = self.rows[j]
            return float(area @ [self.read(k, x, **kw) for k in idx])
        return self.read(j, x, **kw)
