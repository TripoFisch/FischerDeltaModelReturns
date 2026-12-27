"""Rejected two-stream test. Kept outside the production transport solver."""

from copy import deepcopy
from dataclasses import replace
from functools import partial
from pathlib import Path
from unittest.mock import patch

import numpy as np

from fdmr_plugins.dsm2 import driver, qual_driver as qd
from fdmr_plugins.transport import Transport


def section_curve(sec):
    """Surveyed area and area outside the fastest stream, tabulated by stage."""

    # Virtual sections in metres, treat additional wetted width as new lateral strips.
    z = np.array(sec.levels) * 0.3048
    widths = np.array(sec.width) * 0.3048
    # Midpoint strips reproduce the trapezoidal area at the tabulated stages.
    dz = np.diff(z)
    assert np.min(dz) >= 0 and np.diff(widths, axis=1).min() > -1e-5
    bw = np.maximum(0, np.diff(widths, axis=1))
    h0 = z[0] + np.zeros((len(widths), 1))
    bottoms = (z[None, 1:] + z[None, :-1]) / 2
    bed = np.hstack([h0, np.broadcast_to(bottoms, bw.shape)])
    dw = np.hstack([widths[:, :1], bw])
    stage = np.arange(-1.0, 3.81, 0.01)
    depth = np.maximum(0.0, stage[:, None, None] - bed)
    areas = depth * dw
    speed = depth ** (2 / 3)
    A = areas.sum(axis=2)
    C = (areas * speed).sum(axis=2)
    # other extreme: only the deepest strip sets speed
    fastest = np.max(np.where(dw > 0, speed, 0), axis=2)
    minimum = np.divide(C, fastest, out=np.zeros_like(C), where=fastest > 0)

    def avg(y):
        return np.trapezoid(y, axis=1) / (y.shape[1] - 1)

    # The surface streamline runs faster than the depth mean by u*/kappa.
    rough = 0.0432
    depthmean = np.max(np.where(dw > 0, depth, 0), axis=2)
    limit = 1 + rough * np.sqrt(9.81) / (0.41 * np.maximum(depthmean, 0.1) ** (1 / 6))
    return avg(A), avg(A - minimum / limit)


def curves(work):
    read = Path.read_text

    def local(path, *args, **kwargs):
        if path.parent.name == work.name and (work / "run" / path.name).is_file():
            path = work / "run" / path.name
        return read(path, *args, **kwargs)

    with patch.object(Path, "read_text", local):
        inputs = driver.read(work / "run" / "hydro.inp")
    _, _, sections, ids = driver.grid(inputs)
    return [section_curve(sections[ids[j]]) for j in (258, 259)]


class Margins:
    """Separate slow water while the reach drains. Remix it as water rises."""

    def __init__(self, grid, tr, tables):
        self.tables = tables
        self.js = [grid.channel_ids.index(c) for c in (258, 259)]
        self.net = tr.net
        self.offsets = np.cumsum(np.r_[0, tr.net.n[self.js][:-1]])
        self.cells = np.concatenate(
            [np.arange(tr.net.first[j], tr.net.last[j] + 1) for j in self.js]
        )
        self.sides = tr.c[self.cells].copy()

    def bank(self, water):
        result = np.empty_like(water)
        for k, j, (area, slow) in zip(self.offsets, self.js, self.tables):
            n = self.net.n[j]
            dx = self.net.length[j] / n
            result[k : k + n] = np.interp(water[k : k + n] / dx, area, slow) * dx
        return result

    def advance(self, tr, w):
        net, cells, js = self.net, self.cells, self.js
        v0 = tr.v[cells]
        v1 = np.repeat(np.asarray(w.volume[js], float) / net.n[js], net.n[js])
        s0 = getattr(self, "last_bank", self.bank(v0))
        s1 = self.bank(v1)
        s1[np.repeat(v1[self.offsets] > v0[self.offsets], net.n[js])] = 0.0
        self.last_bank = s1
        hold = np.minimum(s0, s1)
        tr.c[cells] = (v0 * tr.c[cells] - hold * self.sides) / (v0 - hold)
        tr.v[cells] = v0 - hold
        vol = np.array(w.volume, dtype=float)
        vol[js] = np.add.reduceat(v1 - hold, self.offsets)
        count = Transport._advance(tr, replace(w, volume=vol))
        core = tr.c[cells]
        mean = (core * (v1 - hold) + self.sides * hold) / v1
        edge = core + np.divide(hold, s1, out=np.zeros_like(s1), where=s1 > 0) * (
            self.sides - core
        )
        self.sides = mean + np.exp(-w.dt / (3600 * 6)) * (edge - mean)
        tr.v[cells], tr.c[cells] = v1, mean
        assert np.all(core > 0) and np.all(self.sides > 0)
        return count


def warm(a, first, tr, tables):
    """Initialize cross-channel contrast using only the preceding 25 hours."""
    origin = first - 300
    past = deepcopy(a.initial)
    qd.run(a.water, a.sources, a.grid, 0, origin, [], start=past, every=origin + 1)
    margins = Margins(a.grid, past, tables)
    past._advance = partial(margins.advance, past)
    qd.run(a.water, a.sources, a.grid, origin, first, [], start=past, every=first + 1)
    for j in margins.js:
        sl = slice(tr.net.first[j], tr.net.last[j] + 1)
        ratio = (tr.c[sl] @ tr.v[sl]) / (past.c[sl] @ past.v[sl])
        tr.c[sl] = past.c[sl] * ratio
        margins.sides[tr.net.channel_of[margins.cells] == j] *= ratio
    tr._advance = partial(margins.advance, tr)
