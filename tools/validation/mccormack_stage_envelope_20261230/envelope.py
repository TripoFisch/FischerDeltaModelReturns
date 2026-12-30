"""Optimistic spatial lower bounds. Never solve with the fitted levels."""

import json

import numpy as np
from cover import codes, load_evidence
from order import geometry


def grade(pred, valid, target):
    fp = int(np.count_nonzero(valid & pred & ~target))
    fn = int(np.count_nonzero(valid & ~pred & target))
    return {"fp": fp, "fn": fn, "misses": fp + fn}


def optimum(rank, train, target, objective=None):
    # Rank ties must enter together, even where the vertical gap is tiny.
    levels, idx, n = np.unique(rank[train], return_counts=True, return_inverse=True)
    wet = np.bincount(idx, weights=target[train], minlength=len(levels))
    error = np.r_[0, np.cumsum(n - 2 * wet)] + wet.sum()
    metric = error if objective is None else np.abs(np.r_[0, n.cumsum()] - objective)
    pos = int(np.argmin(metric))
    if not len(levels):
        return None
    level = levels[pos - 1] if pos else np.nextafter(levels[0], -np.inf)
    assert grade(rank <= level, train, target)["misses"] == error[pos]
    return float(level)


def summary(rank, base, area, level, valid, target, zone):
    # A level infinitesimally above the last included height defines the
    # low end of its occupancy interval. Volume at this limit is diagnostic.
    wet = (rank <= level) & zone
    water = np.maximum(0, level - base) * area * wet
    return {
        **grade(wet, valid & zone, target),
        "level_m": level,
        "wet": int(wet.sum()),
        "volume_m3": float(water.sum()),
    }


def result(ij, xy, bed, spill, area, owner, labels, fixed, v, bare):
    good, c = codes(owner, labels)
    valid = good[0] & (np.isin(c[0], [5, 6]) if bare else True)
    target = c[0] == 6
    clear = np.bincount(owner, weights=np.isin(labels[:, 0], [4, 5, 6]))
    w = np.bincount(owner, weights=labels[:, 0] == 6) / np.maximum(clear, 1)
    fractional = w[valid].sum()
    west = xy[:, 0] < np.median(xy[:, 0])
    rows = {
        "support": int(valid.sum()),
        "target": int(target[valid].sum()),
        "fractional": float(fractional),
        "fixed": grade(fixed, valid, target),
        "native": grade(v > 0, valid, target),
    }
    for k, rank, base in [
        ("flat", bed, bed),
        ("connected", np.maximum(bed, spill), bed),
        ("depth_shift", -v / area, -v / area),
    ]:

        def solve(zone, train, test, amount=None, r=rank, b=base):
            h = optimum(r, train, target, amount)
            if h is None:
                return None
            return summary(r, b, area, h, test, target, zone)

        allcells = np.ones(len(bed), dtype=bool)
        results = {
            "oracle": solve(allcells, valid, valid),
            "area": solve(allcells, valid, valid, fractional),
        }
        results["test_east"] = solve(~west, valid & west, valid & ~west)
        results["test_west"] = solve(west, valid & ~west, valid & west)
        assert results["oracle"]["misses"] <= results["area"]["misses"]
        for size in (2, 4):
            grid = (ij - ij.min(axis=0)) * size // (np.ptp(ij, axis=0) + 1)
            groups = grid[:, 0] + size * grid[:, 1]
            by = []
            for g in np.unique(groups):
                scope = groups == g
                local = solve(scope, scope & valid, scope & valid)
                if local is not None:
                    by.append(local)
            fields = ["fp", "fn", "misses", "volume_m3", "wet"]
            block = {a: sum(b[a] for b in by) for a in fields}
            block["zones"] = len(by)
            assert block["misses"] <= results["oracle"]["misses"]
            results[str(size)] = block
        rows[k] = results
    return rows


def run():
    xy, bed, area, owner, z, fixed, v = load_evidence()
    _, ij, _, spill, *_ = geometry()
    return {
        k: [
            result(ij, xy, bed, spill, area, owner, z[:, :, j], fixed, v, bare)
            for j in range(z.shape[2])
        ]
        for k, bare in [("all", False), ("visible", True)]
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
