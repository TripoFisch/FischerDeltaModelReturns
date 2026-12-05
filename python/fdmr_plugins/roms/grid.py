"""A box of a ROMS model's grid, and its vertical s-coordinates.

ROMS (Shchepetkin and McWilliams 2005, ref:shchepetkin2005) works on an
Arakawa C grid, curvilinear in the horizontal: level, temperature and
salinity at the cells' centres (rho points), the current's two components on
the faces between them (u points between rho points along xi, v points along
eta), each with its own land mask, and the grid's angle at each rho point
(the angle from east to the xi axis, radians). The box is a window of rho
points [eta0, eta1) x [xi0, xi1), and the faces around them: u from xi0 - 1,
v from eta0 - 1.

Vertically the water is in `n` s-levels that follow the bed, their
interfaces at s_w (-1 at the bed to 0 at the surface) with stretching Cs_w,
placed in depth by the model's transform (ROMS's `Vtransform`, as ROMS's
own code computes it, ref:roms_set_depth):

    1:  z0 = hc s + (h - hc) Cs,            z = z0 + zeta (1 + z0 / h)
    2:  z0 = (hc s + h Cs) / (hc + h),      z = zeta + (zeta + h) z0

with h the depth of the bed below the datum and zeta the level. Each level's
share of the depth is the gap between its interfaces over the total depth
h + zeta, so a field's depth mean is its levels' thickness-weighted mean.

The water carried (`upper_m`). A coastal box runs from the shelf, tens of
metres deep, out over the slope, thousands. A mean over the whole depth
there is the deep ocean's slow current, not the current of the water at the
surface that a plume from the shore travels in. So the reach carries the
water down to `upper_m` below the surface, or to the bed where it is
shallower: `interfaces` gives each level's share of that water, levels below
it none. Where the water is shallower than `upper_m` this is the depth mean.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Grid:
    eta: tuple[int, int]  # the rho window [first, last) along eta
    xi: tuple[int, int]  # and along xi
    lon: np.ndarray  # degrees east, rho points (eta, xi)
    lat: np.ndarray
    h: np.ndarray  # m, bed below the datum
    mask: np.ndarray  # rho points: True for water
    angle: np.ndarray  # radians, east to the xi axis
    mask_u: np.ndarray  # u faces (eta, xi + 1), the first at xi0 - 1: True for water
    mask_v: np.ndarray  # v faces (eta + 1, xi), the first at eta0 - 1
    s_w: np.ndarray  # (levels + 1,) bed (-1) to surface (0)
    cs_w: np.ndarray
    hc: float
    vtransform: int

    def save(self, path) -> None:
        np.savez_compressed(path, **{k: np.asarray(v) for k, v in self.__dict__.items()})

    @staticmethod
    def load(path) -> Grid:
        d = np.load(path)
        return Grid(eta=tuple(int(v) for v in d["eta"]), xi=tuple(int(v) for v in d["xi"]),
                    lon=d["lon"], lat=d["lat"], h=d["h"], mask=d["mask"].astype(bool), angle=d["angle"],
                    mask_u=d["mask_u"].astype(bool), mask_v=d["mask_v"].astype(bool), s_w=d["s_w"], cs_w=d["cs_w"],
                    hc=float(d["hc"]), vtransform=int(d["vtransform"]))

    @property
    def shape(self) -> tuple[int, int]:
        return self.lon.shape


def window(lon: np.ndarray, lat: np.ndarray, box: tuple[float, float, float, float]) -> tuple[tuple[int, int], tuple[int, int]]:
    """The smallest rho window holding every rho point in the box (south,
    north, west, east, degrees), one point wider each way, kept one point off
    the grid's own edge (the faces around it must exist)."""
    s, n, w, e = box
    lon = np.where(lon > 180, lon - 360, lon)
    ii, jj = np.nonzero((lat >= s) & (lat <= n) & (lon >= w) & (lon <= e))
    if not len(ii):
        raise ValueError(f"no grid point in the box {box}")
    ne, nx = lon.shape
    return (max(1, int(ii.min()) - 1), min(ne - 1, int(ii.max()) + 2)), (max(1, int(jj.min()) - 1), min(nx - 1, int(jj.max()) + 2))


def interfaces(g: Grid, zeta: np.ndarray, upper_m: float | None = None) -> np.ndarray:
    """Every level's interfaces as fractions of the water carried (the whole
    depth, or with `upper_m` the top `upper_m` where deeper; the module's
    docstring): (levels + 1, eta, xi), surface (0) first, 1 at the bed or at
    `upper_m`, every interface below that at 1."""
    s = g.s_w[::-1][:, None, None]  # surface first
    cs = g.cs_w[::-1][:, None, None]
    h = np.maximum(g.h, 0.1)[None]
    z_ = np.asarray(zeta, dtype=float)[None]
    if g.vtransform == 2:
        z = z_ + (z_ + h) * (g.hc * s + h * cs) / (g.hc + h)
    elif g.vtransform == 1:
        z0 = g.hc * s + (h - g.hc) * cs
        z = z0 + z_ * (1 + z0 / h)
    else:
        raise ValueError(f"ROMS Vtransform {g.vtransform} is not read here")
    total = np.maximum(h + z_, 0.01)
    carried = total if upper_m is None else np.minimum(total, upper_m)
    return np.clip((z_ - z) / carried, 0.0, 1.0)


def carried_depth(g: Grid, zeta: np.ndarray, upper_m: float | None = None) -> np.ndarray:
    """The depth of the water carried (m): h + zeta, at most `upper_m`."""
    total = np.maximum(g.h + np.asarray(zeta, dtype=float), 0.0)
    return total if upper_m is None else np.minimum(total, upper_m)


def depth_mean(values: np.ndarray, frac: np.ndarray) -> np.ndarray:
    """A field in ROMS's levels (levels, eta, xi), bed first as ROMS stores
    them, averaged over the depth by each level's share of it (`interfaces`,
    surface first)."""
    w = np.diff(frac, axis=0)[::-1]  # each level's share, bed first
    v = np.asarray(values, dtype=float)
    ok = np.isfinite(v)
    s = (np.where(ok, v, 0.0) * w).sum(axis=0)
    c = (ok * w).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(c > 0, s / np.where(c > 0, c, 1.0), np.nan)


def in_layers(values: np.ndarray, frac: np.ndarray, bounds: np.ndarray) -> np.ndarray:
    """A field in ROMS's levels (bed first) remapped to published layers
    (`bounds`, fractions of the depth, surface first) by conservative overlap
    (fdmr_plugins.layers, there with one set of interfaces for every column,
    here each column's own): (layers, eta, xi). The layers' thickness-weighted
    mean is the depth mean."""
    src = frac  # (levels + 1, ...), surface first
    v = np.asarray(values, dtype=float)[::-1]  # surface first
    d = np.asarray(bounds, dtype=float)
    top = np.maximum(d[:-1, None, None, None], src[None, :-1])
    bottom = np.minimum(d[1:, None, None, None], src[None, 1:])
    w = np.clip(bottom - top, 0.0, None)  # (layers, levels, eta, xi)
    ok = np.isfinite(v)[None]
    s = (w * np.where(ok, v[None], 0.0)).sum(axis=1)
    c = (w * ok).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(c > 0, s / np.where(c > 0, c, 1.0), np.nan)


def to_rho(g: Grid, u: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A current on the faces (u: ... x eta x (xi + 1), v: ... x (eta + 1) x
    xi, as the window's faces; any leading levels) at the rho points, eastward and northward: each component
    the mean of its two faces that are water (none: still), then turned from
    the grid's axes by its angle. A missing wet face makes that current
    unknown; a land face is excluded, not mistaken for a missing reading."""
    def mean2(a, b, ma, mb):
        a = np.where(ma, np.where(np.isfinite(a), a, np.nan), 0.0)
        b = np.where(mb, np.where(np.isfinite(b), b, np.nan), 0.0)
        n = ma.astype(float) + mb.astype(float)
        return np.where(n > 0, (a + b) / np.where(n > 0, n, 1.0), 0.0)

    ur = mean2(u[..., :, :-1], u[..., :, 1:], g.mask_u[:, :-1], g.mask_u[:, 1:])
    vr = mean2(v[..., :-1, :], v[..., 1:, :], g.mask_v[:-1], g.mask_v[1:])
    ca, sa = np.cos(g.angle), np.sin(g.angle)
    return ur * ca - vr * sa, ur * sa + vr * ca
