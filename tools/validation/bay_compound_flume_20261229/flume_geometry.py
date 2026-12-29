"""Integrate the measured cross-section geometry and the submerged interface."""

import itertools
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from flume_measurements import BED, MYERS, read_archive

B = 1.5
BANK = 0.15
# Number of benches, transverse sum of flat bench widths, horizontal run
# per unit rise of the main and outer walls. The outer walls of A1 are
# vertical in the independent specification (Zahiri et al. Table 1).
GEOMETRY = {
    "A1": (2, 8.20, 1.0, 0.0),
    "A2": (2, 4.50, 1.0, 1.0),
    "A3": (2, 1.50, 1.0, 1.0),
    "A4": (0, 0.0, 1.0, 1.0),
    "A5": (2, 1.95, 1.0, 1.0),
    "A6": (1, 2.25, 1.0, 1.0),
    "A7": (2, 4.50, 1.0, 1.0),
    "A7B": (2, 4.50, 1.0, 1.0),
    "A8": (2, 4.50, 0.0, 1.0),
    "A9": (2, 4.50, 0.0, 1.0),
    "A10": (2, 4.50, 2.0, 1.0),
    "A11": (2, 4.50, 2.0, 1.0),
}
MAXWIDTH = {
    "A1": 10.0,
    "A2": 6.6,
    "A3": 3.6,
    "A4": 2.1,
    "A5": 4.05,
    "A6": 4.35,
    "A7": 6.6,
    "A7B": 6.6,
    "A8": 6.3,
    "A9": 6.3,
    "A10": 6.9,
    "A11": 6.9,
}


@dataclass
class Wet:
    area: np.ndarray
    width: np.ndarray
    perimeter: np.ndarray
    interface: np.ndarray

    def totals(self):
        return self.area.sum(-1), self.width.sum(-1)


@dataclass
class Shape:
    name: str
    # Each physical segment is assigned to the main channel or a bench.
    # A sloping wall is cut exactly at the waterline.
    edges: np.ndarray
    cuts: np.ndarray
    floor_width: float
    slope: float
    scale: float = 1.0

    def scaled(self, length):
        assert length > 0
        arr = self.edges.copy()
        arr[:, 1:] *= length
        return Shape(
            self.name,
            arr,
            self.cuts * length,
            self.floor_width * length,
            self.slope,
            self.scale * length,
        )

    def wet(self, depth):
        h = np.asarray(depth)
        assert np.min(h) >= 0
        rise = self.edges[:, 3] - self.edges[:, 2]
        d = h[..., None] - self.edges[:, 2]
        t = np.where(rise == 0, d > 0, np.clip(d / np.maximum(rise, 1.0e-15), 0.0, 1.0))
        plan = t * self.edges[:, 1]
        area = plan * (d - 0.5 * t * rise)
        length = t * np.hypot(self.edges[:, 1], rise)
        project = np.column_stack([self.edges[:, 0] == j for j in (0, 1)])
        interface = np.maximum(0.0, h[..., None] - self.cuts).sum(-1)
        return Wet(area @ project, plan @ project, length @ project, interface)

    def invert(self, values, fn, steps=45):
        # Use a bracket even for the one-sided section. The area relation
        # is monotone. A wetting bench can make an undivided *discharge*
        # nonmonotone at first wetting. The diagnostics keep such cases.
        v = np.asarray(values)
        assert np.all(v > 0)
        low = np.zeros_like(v, dtype=float)
        high = np.full(v.shape, self.edges[:, 3].max())
        assert np.all(fn(high) >= v), self.name
        for _ in range(steps):
            middle = (low + high) / 2
            below = fn(middle) < v
            low = np.where(below, middle, low)
            high = np.where(below, high, middle)
        return 0.5 * (low + high)

    def level(self, area):
        return self.invert(area, lambda z: self.wet(z).area.sum(-1))


def mapped(label):
    _, info = read_archive(label)
    points = info["profile"]
    segments = []
    bed = 0.55
    limit = 1.153 if label == "M-A" else 1.259
    for (x, y), (u, v) in itertools.pairwise(points):
        side = int(u <= 0.478 or x >= limit)
        segments.append([side, u - x, min(y, v), max(y, v)])
    cuts = [0.051, 0.047] if label == "M-A" else [0.051]
    return Shape(label, np.array(segments), np.array(cuts), bed, 0.001906)


@lru_cache
def shape(label, alternate=False):
    if label in MYERS:
        return mapped(label)
    n, flat, s, r = GEOMETRY[label]
    if alternate and label == "A1":
        flat, r = 7.90, 1.0
    z = BANK
    upper = 0.75
    edges = [[0, B, 0, 0]]
    cuts = []
    for i in range(2):
        top = z if i < n else upper
        edges.append([0, s * top, 0.0, top])
        if i < n:
            edges.append([1, flat / n, z, z])
            edges.append([1, (upper - z) * r, z, upper])
            cuts.append(z)
    sec = Shape(label, np.array(edges), np.array(cuts), B, BED)
    assert np.isclose(sec.wet(0.3).width.sum(), MAXWIDTH[label])
    assert np.isclose(sec.wet(z).area.sum(), z * (B + s * z))
    return sec


def bankfull(label):
    assert label in GEOMETRY
    return 0.18 if label in ("A8", "A9") else 0.22 if label in ("A10", "A11") else 0.20
