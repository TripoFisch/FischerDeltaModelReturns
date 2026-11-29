"""Conservative remapping between layer schemes (docs/contract.md, section 3).

Water is described over its depth by layers: a scheme gives where the layers'
interfaces lie, from the surface (first) down to the bed (last). For a sigma
scheme the positions are fractions of the local depth (0 at the surface, 1 at
the bed); for a z scheme they are metres below the surface. A depth-averaged
("single") scheme is one layer, the whole depth: (0, 1).

Values move from one scheme to another by how much each source layer overlaps
each destination layer, as in the first-order conservative remapping of Jones
(1999, ref:jones1999; the SCRIP user's guide, ref:scrip_guide, chapter
"Conservative Remapping"), there over areas and here over depth: a
destination layer's value is the overlap-weighted mean of the source layers it
covers,

    F_k = (1 / h_k) * sum_n f_n * overlap(n, k),

with h_k the destination layer's thickness. Each source layer's amount
(value times thickness) is shared out among the destination layers it
overlaps and nothing else, so the depth integral (salt or heat per unit area,
for a concentration or a temperature) is kept exactly whatever the two
schemes are. A flux given per layer (a discharge) is an amount already: each
source layer's flux is split by the share of its thickness each destination
layer takes (`kind="amount"`), so the total over depth is kept.

Going from one layer to several spreads the value evenly (the well-mixed
profile); going from several to one gives their thickness-weighted mean, the
depth mean.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

SINGLE = (0.0, 1.0)  # the depth-averaged scheme: one layer, the whole depth


def even_sigma(n: int) -> np.ndarray:
    """The interfaces of n evenly spaced sigma layers, surface (0) to bed (1)."""
    return np.linspace(0.0, 1.0, n + 1)


def check_bounds(bounds: Sequence[float]) -> np.ndarray:
    """A scheme's interfaces as an array, refused unless increasing downward."""
    b = np.asarray(bounds, dtype=float)
    if b.ndim != 1 or len(b) < 2 or not np.all(np.diff(b) > 0):
        raise ValueError(f"layer interfaces must increase from the surface down: {list(b)}")
    return b


def overlap(src: Sequence[float], dst: Sequence[float]) -> np.ndarray:
    """How much of each source layer each destination layer covers:
    [destination layer, source layer], in the schemes' own units."""
    s, d = check_bounds(src), check_bounds(dst)
    top = np.maximum(d[:-1, None], s[None, :-1])
    bottom = np.minimum(d[1:, None], s[None, 1:])
    return np.clip(bottom - top, 0.0, None)


def remap(values: np.ndarray, src: Sequence[float], dst: Sequence[float], kind: str = "state",
          covered_only: bool = False) -> np.ndarray:
    """Values in layers `src` (layer first: [layer, ...]) moved to layers `dst`.

    `kind="state"` (a concentration, a temperature): each destination layer
    takes the overlap-weighted mean of the source layers; the two schemes
    must span the same depth, so that the depth integral is kept.
    `kind="amount"` (a flux or a mass per layer): each source layer's amount
    is split by the share of its thickness each destination layer covers.

    With `covered_only` (states only), the schemes need not span the same
    depth: each destination layer takes the mean over the part of it the
    source covers (SCRIP's "fracarea" normalisation), NaN where it covers
    none. This is for a measured profile that stops short of the surface or
    the bed; it keeps the integral only over the part covered."""
    s, d = check_bounds(src), check_bounds(dst)
    v = np.asarray(values, dtype=float)
    if v.shape[0] != len(s) - 1:
        raise ValueError(f"{v.shape[0]} layers of values for a scheme of {len(s) - 1}")
    w = overlap(s, d)
    if kind == "amount":
        share = w / np.diff(s)[None, :]
        return np.tensordot(share, v, axes=(1, 0))
    if kind != "state":
        raise ValueError(f"kind must be 'state' or 'amount', not {kind!r}")
    if covered_only:
        # Source layers with no value cover nothing.
        ok = np.isfinite(v)
        wv = np.tensordot(w, np.where(ok, v, 0.0), axes=(1, 0))
        cover = np.tensordot(w, ok.astype(float), axes=(1, 0))
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(cover > 0, wv / np.where(cover > 0, cover, 1.0), np.nan)
    if not (np.isclose(s[0], d[0]) and np.isclose(s[-1], d[-1])):
        raise ValueError(f"the schemes span different depths ({s[0]}..{s[-1]} and {d[0]}..{d[-1]})")
    h = np.diff(d)
    return np.tensordot(w / h[:, None], v, axes=(1, 0))


def keep_above(values: np.ndarray, bounds: Sequence[float], mean: np.ndarray, floor: float = 0.0) -> np.ndarray:
    """Layers given the depth mean `mean` (at least `floor`), with no layer
    below `floor`: their departures from their own depth mean are kept, and
    scaled down about the mean only where one would fall below the floor
    (the linear scaling about the cell average of Zhang and Shu 2010,
    ref:zhangshu2010, eq. 1.4, here over depth with only a lower bound).

    For a correction that moves the layers of a column together (a station's
    misfit, the seam at a join) and would take the surface below zero
    salinity: the depth mean stays the corrected one, and the stratification
    is reduced, never reversed, just enough to keep every layer at or above
    zero."""
    b = check_bounds(bounds)
    v = np.asarray(values, dtype=float)
    m = np.asarray(mean, dtype=float)
    dev = v - depth_mean(v, b)
    low = dev.min(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        theta = np.where(low < 0, np.clip((m - floor) / np.where(low < 0, -low, 1.0), 0.0, 1.0), 1.0)
    return m + theta * dev


def depth_mean(values: np.ndarray, bounds: Sequence[float]) -> np.ndarray:
    """The thickness-weighted mean over the layers: remapping to one layer."""
    b = check_bounds(bounds)
    return remap(values, b, (b[0], b[-1]))[0]
