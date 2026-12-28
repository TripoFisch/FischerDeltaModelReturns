"""Local horizontal momentum and free surface at the Sacramento diversions.

A staggered grid on a frozen wet footprint. Positive x is east, y north.
Closed banks carry no normal flow. Open sections distribute imposed flux by
depth^(5/3). Outgoing main river rate closes total flow, leaving the mean
free surface unchanged. This isolates local variations, not the regional tide.
"""

import json
import sys
from pathlib import Path

import numpy as np
from head import BRANCH, START, G, reads
from scipy import ndimage, sparse
from scipy.sparse.linalg import factorized
from terrain import axes, terrain


def geometry(s, dx, level, radius=380):
    ax = axes()
    a, b, c = BRANCH[s]
    center = np.array(ax[c][0].coords[0])
    # Build on the actual 2 m bed first, retaining only water connected
    # to the river and excluding subsided fields on the far side of levees.
    n = int(np.ceil(radius / dx))
    stride = dx // 2
    assert stride * 2 == dx
    points = (np.arange(2 * n * stride) + 0.5) * 2 - n * dx
    x, y = np.meshgrid(points, points)
    r = np.hypot(x, y)
    z, fine = terrain(center[0] + x, center[1] + y, 11)
    wet = (z < level - 0.15) & (r < radius)
    labels, _number = ndimage.label(wet)
    river = labels.ravel()[np.argmin(np.where(wet, r, np.inf))]
    assert river > 0
    use = labels == river

    def block(v):
        return np.mean(v.reshape(2 * n, stride, 2 * n, stride), axis=(1, 3))

    depth = block(np.where(use, level - z, 0.0))
    active = (block(use) > 0.49) & (depth > 0.25)
    part = ndimage.label(active)[0]
    active = part == part[n, n]
    assert part[n, n] > 0
    X, Y = block(x), block(y)
    # The source cells are one mesh interval inside the artificial boundary.
    # Require three distinct arcs and a wet bed below each one.
    d = np.hypot(X, Y)
    rim = active & (d > radius - 1.5 * dx)
    directions = []
    for j in (a, b, c):
        l = ax[j][0]
        p = (
            np.asarray(l.interpolate(l.length - radius if j == a else radius).coords[0])
            - center
        )
        directions.append(p / np.linalg.norm(p))
    facing = np.stack([v[0] * X + v[1] * Y for v in directions])
    gate = [
        rim & (facing.argmax(axis=0) == k) & (facing[k] > 0.82 * radius)
        for k in range(3)
    ]
    assert min(np.count_nonzero(v) for v in gate) > 2
    return {
        "active": active,
        "X": X,
        "Y": Y,
        "depth": depth,
        "gate": gate,
        "cover": float(fine[use].mean()),
        "direction": np.array(directions),
        "center": center,
        "roughness": float(ax[a][1]["manning"]),
    }


class Patch:
    """Linearized continuity, advective acceleration, Manning drag, implicit gravity."""

    def __init__(self, s, dx, level, dt=1.5, rotate=True):
        g = self.geo = geometry(s, dx, level)
        self.dx = dx
        self.dt = dt
        self.advect = rotate
        m = g["active"]
        h = g["depth"][m].astype(float)
        size = len(h)
        self.h = h
        self.source = np.zeros((size, 3))
        for j, gate in enumerate(g["gate"]):
            weights = h ** (5 / 3) * gate[m]
            self.source[:, j] = weights / weights.sum() / dx**2
        labels = np.full(m.shape, -1, int)
        labels[m] = np.arange(size)
        # Internal face connecting cell i to its positive-direction neighbor j.
        ii, jj, axis, down, up = [], [], [], [], []
        start = 0
        for k in (1, 0):
            others = np.roll(labels, -1, k)
            valid = m & (others >= 0)
            ii.extend(labels[valid])
            jj.extend(others[valid])
            n = valid.sum()
            axis.extend([1 - k] * n)
            index = np.full(m.shape, -1, int)
            index[valid] = np.arange(n) + start
            start += n
            down.append([np.roll(index, 1, a)[valid] for a in (1, 0)])
            up.append([np.roll(index, -1, a)[valid] for a in (1, 0)])
        self.i = i = np.array(ii)
        self.j = j = np.array(jj)
        self.axis = axis = np.array(axis)
        self.cells = np.arange(start)
        self.dof = len(i)
        self.offset_i = axis * size + i
        self.offset_j = axis * size + j
        self.minus = np.concatenate(down, axis=1)
        self.plus = np.concatenate(up, axis=1)
        # Free slip beyond a tangential wall. A missing normal neighbor
        # carries zero flow unless at an artificial inlet or outlet.
        at_exit = self.source.sum(1) > 0
        for a in (0, 1):
            for shifts in (self.minus, self.plus):
                absent = shifts[a] < 0
                wall = absent & (axis == a) & ~(at_exit[i] | at_exit[j])
                shifts[a, absent] = self.cells[absent]
                shifts[a, wall] = start
        self.depth = 2 * h[i] * h[j] / (h[i] + h[j])
        self.drag = G * g["roughness"] ** 2 / self.depth ** (4 / 3)
        b = sparse.csr_matrix(
            (
                np.tile([-1.0, 1.0], len(i)),
                (np.repeat(self.cells, 2), np.column_stack((i, j)).ravel()),
            ),
            shape=(start, size),
        )
        self.divergence = (b.T @ sparse.diags(self.depth * dt / dx)).tocsr()
        self.pressure = factorized(
            (sparse.eye(size) + G * dt / dx * (self.divergence @ b)).tocsc()
        )
        self.eta = np.zeros(size)
        self.v = np.zeros(start)
        self.worst = 0.0
        self.slope = 0.0
        self.max_speed = 0.0
        self.storage = 0.0

    def vector(self):
        n = len(self.h)
        return 0.5 * (
            np.bincount(self.offset_i, self.v, 2 * n)
            + np.bincount(self.offset_j, self.v, 2 * n)
        ).reshape(2, n)

    def advance(self, approach, branch):
        v = self.v
        dt = self.dt
        dt_dx = dt / self.dx
        sources = self.source @ np.array([approach, branch - approach, -branch])
        c = self.vector()
        cross = 0.5 * (c[1 - self.axis, self.i] + c[1 - self.axis, self.j])
        speed = np.hypot(v, cross)
        vmax = float(speed.max())
        self.max_speed = max(self.max_speed, vmax)
        if self.advect:
            vx = np.where(self.axis == 0, v, cross)
            vy = np.where(self.axis == 1, v, cross)
            assert np.max(abs(vx) + abs(vy)) * dt_dx < 0.98, vmax
            pad = np.r_[v, 0.0]
            acc = np.zeros_like(v)
            for direction, a in enumerate((vx, vy)):
                acc += np.maximum(a, 0.0) * (v - pad[self.minus[direction]])
                acc += np.minimum(a, 0.0) * (pad[self.plus[direction]] - v)
            provisional = v - acc * dt_dx
        else:
            provisional = v
        provisional = provisional / (1 + dt * speed * self.drag)
        prev = self.eta
        surface = self.pressure(prev + dt * sources + self.divergence @ provisional)
        self.v = provisional - G * dt_dx * (surface[self.j] - surface[self.i])
        self.eta = surface
        self.slope = float(np.max(abs(surface - prev)))
        residual = surface - prev - dt * sources - self.divergence @ self.v
        self.worst = max(self.worst, float(abs(residual).max()))
        self.storage = max(self.storage, abs(float(surface.sum())) * self.dx**2)
        assert np.min(surface + self.h) > 0 and self.worst < 1e-9

    def probe(self):
        # Fixed geographic sample polygons, outside the source strips.
        g = self.geo
        p = np.column_stack([g[a][g["active"]] for a in ("X", "Y")])
        along = p @ g["direction"].T
        normal = p @ np.column_stack([-g["direction"][:, 1], g["direction"][:, 0]]).T
        masks = [
            (abs(along[:, 2] - x) < 22) & (abs(normal[:, 2]) < 33) for x in (85, 160)
        ]
        masks.insert(0, np.linalg.norm(p, axis=1) < 30)
        masks.append((abs(along[:, 0] - 170) < 25) & (abs(normal[:, 0]) < 45))
        masks.append((abs(along[:, 1] - 170) < 25) & (abs(normal[:, 1]) < 45))
        assert all(np.count_nonzero(m) >= 3 for m in masks)
        return masks

    def values(self, masks):
        return np.array([np.mean(self.eta[m]) for m in masks])


def forcing(s, p):
    _, _, f = reads()
    i, j, h = [list(f["ids"]).index(k) for k in BRANCH[s]]
    t = f["t"]
    times = np.where((t > START) & (t % 900 == 0))[0]
    speed = f["q"][times, i, 1] / f["area"][times, i, 1]
    k = times[np.argmin(abs(speed - np.quantile(speed, p)))]
    return {
        "time": int(t[k]),
        "level": float(f["z"][k, h, 0]),
        "approach": float(f["q"][k, i, 1]),
        "bypass": float(f["q"][k, j, 0]),
        "branch": float(f["q"][k, h, 0]),
        "speed": float(f["q"][k, i, 1] / f["area"][k, i, 1]),
    }


def solve(s, p, dx, advect):
    info = forcing(s, p)
    dt = 2.0
    obj = Patch(s, dx, info["level"], dt, advect)
    masks = obj.probe()
    for _ in range(12):
        obj.advance(0.0, 0.0)
    assert obj.max_speed == 0 and obj.storage == 0
    record = []
    for i in range(3000):
        factor = 0.5 - 0.5 * np.cos(np.pi * min(i / 450.0, 1.0))
        obj.advance(info["approach"] * factor, info["branch"] * factor)
        if i >= 2400:
            record.append(obj.values(masks) * 1000.0)
    samples = np.array(record)
    delta = samples[:, 1:] - samples[:, :1]
    g = obj.geo
    out = dict(
        info,
        dx=dx,
        mode="full" if advect else "drag",
        cells=len(obj.h),
        seconds=dt * 3000,
        coverage=g["cover"],
        residual_m=obj.worst,
        storage_m3=obj.storage,
        peak_speed=obj.max_speed,
        min_depth=float(np.min(obj.h + obj.eta)),
        probes_mm=np.mean(samples, axis=0).tolist(),
        delta_mm=np.mean(delta, axis=0).tolist(),
        uncertainty_mm=np.std(delta, axis=0).tolist(),
        half_change_mm=abs(
            delta[:300].mean(axis=0) - delta[300:].mean(axis=0)
        ).tolist(),
    )
    if p == 0.5 and advect:
        np.savez_compressed(
            f"{s}-{dx}-plan.npz",
            X=g["X"],
            Y=g["Y"],
            active=g["active"],
            h=obj.h,
            u=obj.vector(),
            surface=obj.eta,
            probes=np.array(masks),
        )
    return out


if __name__ == "__main__":
    s = sys.argv[1]
    dx = int(sys.argv[2])
    rows = []
    for p in (0.5, 0.005, 0.1, 0.9):
        for enabled in (False, True):
            r = solve(s, p, dx, enabled)
            rows.append(dict(r, quantile=p))
            print(
                s,
                dx,
                p,
                enabled,
                round(r["delta_mm"][0], 3),
                round(r["uncertainty_mm"][0], 5),
                round(r["peak_speed"], 3),
            )
    Path(f"{s}-{dx}-plan.json").write_text(
        json.dumps(rows, indent=2, allow_nan=False) + "\n"
    )
