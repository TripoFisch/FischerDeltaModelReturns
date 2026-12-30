"""Moving-width check based only on paired hydraulic sections and their levels."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from forms import CHANNELS, LEGACY
from mud import GEOMETRY, Shelf, partitions
from paths import run
from replay import DATES, digest

MOVING = ("moving", "moving_settle")


def integral(levels, widths, h):
    """Integral of a monotone piecewise-linear wetted top width."""
    z, w = np.asarray(levels, float), np.asarray(widths, float)
    if np.any(np.diff(z) <= 0.0) or np.any(np.diff(w) < 0.0) or w.min() < 0.0:
        raise ValueError("Unusable width table")
    if np.min(h) < z[0] or np.max(h) > z[-1]:
        raise ValueError("Extrapolated section")
    cum = np.r_[0.0, np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(z))]
    i = np.minimum(np.searchsorted(z, h, side="right") - 1, len(z) - 2)
    return cum[i] + 0.5 * (w[i] + np.interp(h, z, w)) * (h - z[i])


def strips(levels, widths, height, edge):
    """Separate lateral strips using the width at the bed break."""
    if np.any(height <= edge):
        raise ValueError("Fully exposed bench")
    total = np.interp(height, levels, widths)
    low = np.interp(edge, levels, widths)
    area = integral(levels, widths, height)
    base = integral(levels, widths, edge) + low * (height - edge)
    return np.array([total - low, total * 0.0 + low]), np.array([area - base, base])


def tables(w, date):
    if date not in DATES:
        raise ValueError("Unregistered day")
    src = (w if date == "11-19" else w / date) / "network.pickle"
    assert digest(src) == json.loads(LEGACY.read_bytes())[date]["runs"]["7"]["water"]
    with src.open("rb") as handle:
        g, water, ch, z = pickle.load(handle)
    edge = json.loads(GEOMETRY.read_bytes())["receipt"]["bottom_m"]
    widths = []
    areas = []
    support = {}
    for n in CHANNELS:
        j = g.channel_ids.index(n)
        sections = ch[j][4]
        if len(sections) != 2:
            raise ValueError("Expected two bounding sections")
        x = (np.arange(g.net.n[j]) + 0.5) / g.net.n[j]

        def mix(values, ratio=x):
            a, b = values
            return a[:, :, None] * (1.0 - ratio) + b[:, :, None] * ratio

        ends = [
            strips(s[0], s[1], z[j][:, k].astype(float), edge)
            for k, s in enumerate(sections)
        ]
        surf = mix([a[0] for a in ends])
        cross = mix([a[1] for a in ends])
        discrepancy = (
            cross.sum(axis=0).mean(axis=1) * g.net.length[j] / water.volume[:, j] - 1
        )
        support[str(n)] = {
            "heights": [float(z[j].min()), float(z[j].max())],
            "maximum_relative_volume_difference": abs(discrepancy).max(),
            "width_at_edge": [float(np.interp(edge, s[0], s[1])) for s in sections],
        }
        widths.append(surf)
        areas.append(cross)
    widths = np.concatenate(widths, axis=2)
    areas = np.concatenate(areas, axis=2)
    if np.any(widths <= 0.0) or np.any(areas <= 0.0):
        raise ValueError("Dry strip")
    f = widths / widths.sum(axis=0)
    r = (areas / areas.sum(axis=0)) / f
    v, q, t = partitions(f, r)
    return (f, r, v, q, t), support


class Moving(Shelf):
    def __init__(self, mode, tables, *args):
        super().__init__("settle" if mode == "moving_settle" else "split", *args)
        self.variant = mode
        self.arrays, self.info = tables

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] >= self.issue:
            self.area, self.r, self.volume, self.flow, self.stress = (
                x[:, record, :] for x in self.arrays
            )
        super().step(record, tr, geo, flow, dt)

    def budget(self):
        keep = self.clock > self.issue
        self.area, self.r, self.volume, self.flow, self.stress = (
            a[:, keep, :].mean(axis=1) for a in self.arrays
        )
        result = super().budget()
        result["shelf"]["test"] = self.variant
        result["shelf"]["profiles"] = self.info
        return result


def execute(w, out, date, modes):
    t = tables(w, date)
    for mode in modes:
        if mode not in MOVING:
            raise ValueError("Unknown mode")
        dest = out / mode
        dest.mkdir(exist_ok=True)

        def factory(*args, test=mode):
            return Moving(test, t, *args)

        print(mode, date, flush=True)
        run(w, dest, date, [7], factory=factory, unaltered=False)


if __name__ == "__main__":
    execute(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or MOVING)
