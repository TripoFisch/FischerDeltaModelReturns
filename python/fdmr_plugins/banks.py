"""A network channel's bank type from a region's shoreline survey (#139).

Region-neutral: any network whose channels have centrelines (DWR's DSM2 grid,
a network built from open data such as the Rhine-Meuse's or the Columbia's)
and any shoreline survey given as classed lines (NOAA's ESI classes, or a
region's own) mapped to the bank types of substances/banks.toml.

A channel's bank type is the type of the shoreline nearest its centreline,
sampled every `step_m` along it: each sample takes the class of the nearest
shoreline within `near_m` (none farther), and the channel takes the type
covering most of its samples, if typed samples cover at least half of them
(`MIN_TYPED_SHARE`). A channel the survey does not reach, or reaches over
less than half its length, is untyped: no default is assumed, and nothing
strands there. The engine takes one bank type per channel
(fdmr_compute::network::banks).

What a bank's type does to the water (its Manning's n, and so the channel's
shear velocity and lateral mixing) is the engine's, from the bank type's n
in substances/banks.toml (fdmr_math::fate::composite_manning).
"""

from __future__ import annotations

import math
from collections import Counter

import numpy as np

M_PER_DEG = 111_320.0  # m per degree of latitude (and of longitude at the equator)
MIN_TYPED_SHARE = 0.5  # a channel is typed where at least half its length has a typed shore near it (FDMR's choice)


def _densify(line, kx: float, step_m: float) -> np.ndarray:
    """Points every `step_m` (at most) along a line of (lon, lat), in local metres."""
    a = np.asarray(line, dtype=float)
    out = []
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        n = max(1, int(math.hypot((x1 - x0) * kx, (y1 - y0) * M_PER_DEG) / step_m))
        f = np.arange(n) / n
        out.append(np.c_[(x0 + f * (x1 - x0)) * kx, (y0 + f * (y1 - y0)) * M_PER_DEG])
    out.append(np.array([[a[-1, 0] * kx, a[-1, 1] * M_PER_DEG]]))
    return np.concatenate(out)


def channel_banks(channels: dict, lines: list[dict], class_to_bank: dict[str, str], near_m: float,
                  step_m: float = 50.0) -> dict:
    """Each channel's bank type from shoreline lines ({"esi": class, "line":
    [[lon, lat], ...]}) and their classes' bank types. `channels`: {id: line of
    (lon, lat)}. Returns {id: {"type": bank id or None, "samples": n, "by_type":
    {bank id: samples}}} for every channel given."""
    from scipy.spatial import cKDTree

    if not channels:
        return {}
    lat0 = float(np.mean([p[1] for ln in channels.values() for p in ln]))
    kx = math.cos(math.radians(lat0)) * M_PER_DEG
    pts, cls = [], []
    for ln in lines:
        p = _densify(ln["line"], kx, 20.0)
        pts.append(p)
        cls += [ln["esi"]] * len(p)
    tree = cKDTree(np.concatenate(pts)) if pts else None
    out = {}
    for cid, line in channels.items():
        s = _densify(line, kx, step_m)
        counts: Counter = Counter()
        if tree is not None:
            d, j = tree.query(s)
            for dd, jj in zip(d, j):
                bank = class_to_bank.get(cls[jj]) if dd <= near_m else None
                if bank:
                    counts[bank] += 1
        typed = sum(counts.values())
        best = counts.most_common(1)[0][0] if counts else None
        out[cid] = {"type": best if typed >= MIN_TYPED_SHARE * len(s) else None, "samples": len(s),
                    "by_type": dict(sorted(counts.items()))}
    return out
