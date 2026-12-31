"""Physical constraints at actual fine-grid half edges, without altering nodal budgets."""

from types import SimpleNamespace

import h5py
import numpy as np
from acquire import FIRST, ensure, name


def boundary(a, t):
    # Use precisely the declared regional cut criteria for this hypothesis.
    # The pressure grid's true open-edge IDs are absent from the source file.
    with h5py.File(a.raw / name(FIRST)) as ds:
        lon = (ds["lon"][:].astype(float) + 180) % 360 - 180
        bed = ds["h"][:].astype(float)
    i = t.node
    j = i[t.next]
    ocean = (lon < -122.52) & (bed > 15.0)
    upstream = lon > -121.802
    sea = ~t.shared & ocean[i] & ocean[j]
    delta = ~t.shared & (upstream[i] | upstream[j])
    banks = ~(t.shared | sea | delta)
    ensure(np.any(sea) and np.any(delta) and np.any(banks), "missing shore role")
    return SimpleNamespace(
        sea=sea,
        upstream=delta,
        bank=banks,
        uncertain=~t.shared & ((upstream[i] != upstream[j]) | (ocean[i] != ocean[j])),
    )


def traces(t, height, u):
    i = np.flatnonzero(t.shared)
    a = t.node[i]
    b = t.node[t.next[i]]
    h = 0.75 * height[a] + 0.25 * height[b]
    area = h * np.linalg.norm(t.outward[i], axis=1)

    def normal(k):
        return h * np.einsum("ki,ki->k", u[t.cell[k]], t.outward[i])

    own = normal(i)
    other = normal(t.next_star[i])
    # Both source elements use the exact same aperture and orientation.
    low = np.minimum(own, other)
    high = np.maximum(own, other)
    allow = 0.10 * area + 0.10 * np.minimum(abs(own), abs(other))
    lo = np.where(low > 0.10 * area, np.maximum(low - allow, 0), low - allow)
    hi = np.where(high < -0.10 * area, np.minimum(high + allow, 0), high + allow)
    ensure(np.all(lo <= hi), "empty half-edge interval")
    return SimpleNamespace(
        i=i,
        node=a,
        own=own,
        other=other,
        mean=0.5 * (own + other),
        lo=lo,
        hi=hi,
        area=area,
        agreed=(low > 0.10 * area) | (high < -0.10 * area),
    )


def shape(t, base, tr, key):
    i = tr.i
    raw = base.r[i]
    clips = (raw < tr.lo) | (raw > tr.hi)
    changed_vertex = np.unique(tr.node[clips])
    path = ~t.cyclic
    pth = path[changed_vertex]
    info = {
        "outside": int(clips.sum()),
        "vertices": len(changed_vertex),
        "boundary_changed": int(pth.sum()),
    }
    if key == "mean":
        result = tr.mean
    elif key == "limiter":
        result = np.clip(raw, tr.lo, tr.hi)
    elif key == "cycle":
        # Changing all outward half edges of a cycle by the same signed flux
        # preserves every sector divergence. At fixed boundary stars or where
        # the admissible intervals do not intersect, limit faces directly.
        lo = np.full(len(t.degree), -np.inf)
        hi = np.full(len(t.degree), np.inf)
        np.maximum.at(lo, tr.node, tr.lo - raw)
        np.minimum.at(hi, tr.node, tr.hi - raw)
        allowed = (lo <= hi) & ~path
        shift = np.minimum(np.maximum(lo, 0.0), hi)
        result = np.where(allowed[tr.node], raw + shift[tr.node], np.clip(raw, tr.lo, tr.hi))
        info.update(
            shifted_stars=int(np.sum((shift != 0) & allowed)),
            incompatible_stars=int(np.sum((lo > hi) & ~path)),
            fallback_vertices=int(np.sum(~allowed[changed_vertex])),
        )
    else:
        raise ValueError("unknown limiter")
    ensure(np.all((result >= tr.lo - 1e-7) & (result <= tr.hi + 1e-7)), "trace limit")
    change = np.zeros_like(base.r)
    change[i] = result - raw
    inbound = np.zeros_like(base.left)
    inbound[t.next_star[i]] = -change[i]
    sector = change + inbound
    budget = np.bincount(t.node, sector, minlength=len(t.degree))
    ensure(np.max(abs(budget)) < 1e-7, "altered native volume budget")
    r = base.r.copy()
    left = base.left.copy()
    r[i] = result
    left[t.next_star[i]] = -result
    target = base.target + sector
    j = 0.5 * target - r - base.median
    balance = np.max(abs(left - base.median[t.prev] - j - 0.5 * target))
    ensure(balance < 1e-7, "unbalanced quadrilateral")
    info.update(
        max_imbalance_m3_s=float(np.max(abs(budget))),
        sector_changes=int(np.sum(abs(sector) > 1e-8)),
        max_sector_m3_s=float(np.max(abs(sector))),
    )
    return SimpleNamespace(target=target, r=r, left=left, j=j, median=base.median), info
