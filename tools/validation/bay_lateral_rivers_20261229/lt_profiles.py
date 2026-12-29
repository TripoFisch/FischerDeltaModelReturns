"""Ordered survey profiles and exact wet edges for the lateral momentum solve."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import pairwise

import numpy as np
from flume_geometry import BANK, GEOMETRY, B, shape
from flume_measurements import MYERS, PRIMARY, ROUGH, read_archive
from flume_newcastle import MAIN as MAIN_WIDTH
from flume_newcastle import SIDE, SITES, parsed

from lt_sources import SETUPS, site

LAB = (*PRIMARY, *MYERS, *SITES)


@dataclass(frozen=True)
class Profile:
    name: str
    xy: np.ndarray
    slope: float
    zones: np.ndarray
    limits: np.ndarray
    main: np.ndarray

    @property
    def lo(self):
        return np.min(self.xy[:, 1])

    @property
    def hi(self):
        return np.max(self.xy[:, 1])

    @property
    def rough(self):
        return self.name in ROUGH


def laboratory(key, xy, zones, slope):
    points = np.array(xy)
    return Profile(
        key, points, slope, np.array(zones), points[[0, -1], 0], np.array(zones)
    )


def frc(key):
    # Construct each side from the core outward, then reverse the left.
    n, flat, s, r = GEOMETRY[key]
    high = 0.75
    points = []
    cuts = []
    for i in range(2):
        x = B / 2.0
        side = [[x, 0.0]]
        if i < n:
            x += s * BANK
            side.append([x, BANK])
            cuts.append(x)
            x += flat / n
            side.append([x, BANK])
            side.append([x + r * (high - BANK), high])
        else:
            side.append([x + s * high, high])
            cuts.append(x + s * high)
        here = np.array(side)
        points.append(here if i else here[::-1] * [-1.0, 1.0])
    return laboratory(key, np.vstack(points), [-cuts[0], cuts[1]], shape(key).slope)


@lru_cache
def profile(key, alternate=False):
    if key in GEOMETRY:
        return frc(key)
    if key in SETUPS:
        s = site(key)
        return Profile(key, s.points, s.slope, s.zones, s.ranges(alternate), s.main)
    if key in MYERS:
        pts = read_archive(key)[1]["profile"]
        return laboratory(
            key, pts, [0.478, 1.153 if key == "M-A" else 1.259], shape(key).slope
        )
    if key in SITES:
        rec = parsed()[key]
        d = MAIN_WIDTH * 0.5
        f = d + SIDE
        z = rec.head
        xy = [
            [-f, 1.0],
            [-f, z],
            [-d, z],
            [-d, 0.0],
            [d, 0.0],
            [d, z],
            [f, z],
            [f, 1.0],
        ]
        return laboratory(key, xy, [-d, d], rec.sec.slope)
    raise KeyError(key)


def levels(key):
    if key in SETUPS:
        return site(key).h, site(key).q
    rows = parsed()[key].data if key in SITES else read_archive(key)[0]
    return rows[:, 0], rows[:, 1]


@dataclass
class Wet:
    stage: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    left: np.ndarray
    right: np.ndarray
    bed: np.ndarray
    walls: np.ndarray
    face: np.ndarray
    zone: np.ndarray
    side: np.ndarray

    def totals(self, values):
        return np.bincount(self.row, weights=values, minlength=len(self.stage))

    @property
    def dx(self):
        return self.right - self.left

    @property
    def area(self):
        return self.dx * self.depth

    @property
    def perimeter(self):
        return self.bed + self.walls

    @property
    def lengths(self):
        return self.totals(self.dx)

    @property
    def spaces(self):
        return self.totals(self.area)

    @property
    def widths(self):
        return self.totals(self.perimeter)


@dataclass(frozen=True)
class Grid:
    profile: Profile
    # Nonvertical bed segments between successive zone or grid boundaries.
    x0: np.ndarray
    x1: np.ndarray
    z0: np.ndarray
    z1: np.ndarray
    walls: tuple

    def wet(self, stage, connected=True):
        h = np.atleast_1d(stage).astype(float)
        if h.ndim != 1 or not np.all(np.isfinite(h)):
            raise ValueError("stages")
        # Exact linear interpolation at a shoreline. Vertical sides are
        # kept separately to avoid cells with zero water and finite drag.
        a = h[:, None] - self.z0
        b = h[:, None] - self.z1
        mask = np.maximum(a, b) > 0
        left = np.clip(a / np.where(a == b, 1.0, a - b), 0.0, 1.0)
        lo = np.where(a < 0, left, 0.0)
        hi = np.where(b < 0, left, 1.0)
        full = self.x1 - self.x0
        start = self.x0 + lo * full
        stop = self.x0 + hi * full
        mask &= stop - start > 1.0e-12
        face = np.zeros_like(a)
        face[:, :-1] = np.where(
            mask[:, :-1] & mask[:, 1:],
            np.maximum(0.0, np.minimum(b[:, :-1], a[:, 1:])),
            0.0,
        )
        center = 0.5 * (self.x1 + self.x0)
        zone = np.searchsorted(self.profile.zones, center)
        core = (center > self.profile.main[0]) & (center < self.profile.main[1])
        if connected:
            # Each disconnected component must have direct wet core
            # support. There can be several such groups in one section.
            ends = np.cumsum((face <= 0)[:, ::-1], axis=1)[:, ::-1]
            for j in range(len(h)):
                which = ends[j, mask[j] & core]
                mask[j] &= np.isin(ends[j], which)
            face = np.where(mask, face, 0.0)
        row, col = np.nonzero(mask)
        if len(np.unique(row)) != len(h):
            raise ValueError("dry or unsupported cross section")
        edge = np.hypot(full, self.z1 - self.z0)
        bed = edge[col] * (hi - lo)[row, col]
        d = 0.5 * (np.maximum(a[row, col], 0.0) + np.maximum(b[row, col], 0.0))
        sides = np.zeros_like(a)
        for wall, z0, z1 in self.walls:
            sides[:, wall] += np.clip(h - z0, 0.0, z1 - z0)
        side = sides[row, col]
        return Wet(
            h,
            row,
            d,
            start[row, col],
            stop[row, col],
            bed,
            side,
            face[row, col],
            zone[col],
            ~core[col],
        )


def make_grid(sec, n=96):
    lower, upper = sec.limits
    dx = (upper - lower) / n
    xz = sec.xy
    assert np.all(np.diff(xz[:, 0]) >= 0)
    cuts = np.unique(np.r_[np.linspace(lower, upper, n + 1), sec.zones, sec.main])
    segments = []
    walls = []
    for (x, z), (u, v) in pairwise(xz):
        if x == u:
            if lower <= x <= upper and z != v:
                # The deeper side owns the vertical wetted surface.
                walls.append((len(segments) - int(v > z), min(z, v), max(z, v)))
            continue
        lo = max(lower, x)
        hi = min(upper, u)
        if lo >= hi:
            continue
        inside = cuts[(cuts > lo + 1.0e-12 * dx) & (cuts < hi - 1.0e-12 * dx)]
        xx = np.r_[lo, inside, hi]
        zz = np.interp(xx, [x, u], [z, v])
        segments.extend(zip(xx[:-1], xx[1:], zz[:-1], zz[1:], strict=True))
    assert all(0 <= i < len(segments) for i, _, _ in walls)
    x0, x1, z0, z1 = np.asarray(segments).T
    assert np.min(x1 - x0) > 0 and np.allclose(x1[:-1], x0[1:])
    return Grid(sec, x0, x1, z0, z1, tuple(walls))


@lru_cache
def grid(key, n=96, alternate=False):
    return make_grid(profile(key, alternate), n)
