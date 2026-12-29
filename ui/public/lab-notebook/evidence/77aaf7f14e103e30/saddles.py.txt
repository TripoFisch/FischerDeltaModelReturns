"""Map the lowest continuous sill from every passive bank to its owner's deep water."""

from __future__ import annotations

import heapq
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.ndimage import binary_erosion

import paths
from original import (
    GRIDS,
    THRESHOLD,
    WORK,
    H,
    digest,
    frozen,
    mesh,
    physical,
    press,
    read,
)

STEP = paths.STEP


def crest(z, owner, deep):
    # Flood outward in order of rising water. The first visit minimises
    # the maximum intervening bed, since the destination bed is fixed.
    assert z.shape == owner.shape == deep.shape and np.all(owner[deep] >= 0)
    keep = owner >= 0
    start = deep & (~binary_erosion(deep))
    level = np.full(z.shape, np.inf)
    level[deep] = -THRESHOLD
    todo = [(-THRESHOLD, int(i)) for i in np.flatnonzero(start)]
    heapq.heapify(todo)
    n, m = z.shape
    working = level.ravel()
    bed = z.ravel()
    tags = owner.ravel()
    while todo:
        h, i = heapq.heappop(todo)
        y, x = divmod(i, m)
        for j in (
            i - 1 if x else i,
            i + 1 if x + 1 < m else i,
            i - m if y else i,
            i + m if y + 1 < n else i,
        ):
            if tags[j] == tags[i] and working[j] == np.inf:
                v = max(h, bed[j])
                working[j] = v
                heapq.heappush(todo, (v, j))
    valid = np.isfinite(level)
    assert np.all(keep[valid]) and (z[valid] <= level[valid]).all()
    return level


def gather(z, owner, deep):
    head = crest(z, owner, deep)
    pieces = []
    direct = 0
    rejected = 0
    for inv in (False, True):
        k, b, d = (x.T if inv else x for x in (owner, head, deep))
        l = k[:, :-1]
        r = k[:, 1:]
        potential = (l >= 0) & (r >= 0) & (l != r)
        mobile = d[:, :-1] & d[:, 1:]
        direct += int((potential & mobile).sum())
        thresholds = np.maximum(b[:, :-1], b[:, 1:])
        supported = potential & (~mobile) & np.isfinite(thresholds)
        rejected += int((potential & (~mobile) & ~np.isfinite(thresholds)).sum())
        i = l[supported]
        j = r[supported]
        pieces.append((np.minimum(i, j), np.maximum(i, j), thresholds[supported]))
    raw, ix = np.unique(
        np.stack(
            [np.concatenate(x) for x in zip(*[p[:2] for p in pieces], strict=True)],
            axis=1,
        ),
        axis=0,
        return_inverse=True,
    )
    h = np.concatenate([item[-1] for item in pieces])
    ix = ix.ravel()
    # Be conservative with elevations represented at binary precision.
    level = np.searchsorted(mesh.LEV, h)
    assert np.min(level) >= 0 and np.max(level) <= 60
    gap = mesh.LEV[level] - h
    assert gap.min() >= 0 and gap.max() <= 0.1 + 1.0e-8
    counts = np.bincount(ix * 61 + level, minlength=len(raw) * 61).reshape(len(raw), 61)
    info = {
        "omitted_parcels": int(((owner >= 0) & ~np.isfinite(head)).sum()),
        "omitted_borders": rejected,
        "existing_borders": direct,
        "handled_contacts": int(h.size),
        "levels_ceiled_median_m": np.median(gap),
        "levels_ceiled_max_m": np.max(gap),
        "buried_to_3m": int(counts[:, -1].sum()),
        "pairs_before": len(raw),
    }
    present = counts[:, :-1].sum(axis=1) > 0
    info.update(
        pairs=int(present.sum()),
        active_at_zero=int(np.sum(counts[:, :30].sum(axis=1) > 0)),
    )
    return raw[present], counts[present], info


def potential(h, b):
    return STEP * np.sqrt(press.G) * np.maximum(h - b, 0.0) ** 1.5 / 3.0


class Overfall:
    def __init__(self, pairs, counts, n):
        self.left, self.right = pairs.T
        self.labels = np.arange(len(self.left))
        self.n = n
        self.levels = counts @ potential(mesh.LEV[None, :], mesh.LEV[:, None])
        self.slopes = np.diff(self.levels, axis=1) * 10
        assert np.all(self.slopes >= 0)
        self.size = len(self.left)
        c = self.slopes[:, 30]
        a, b = self.left, self.right
        self.tangent = sparse.coo_matrix(
            (np.r_[c, c, -c, -c], (np.r_[a, b, b, a], np.r_[a, b, a, b])), shape=(n, n)
        ).tocsr()

    def evaluate(self, z):
        k = np.clip(np.floor(z * 10).astype(np.int32) + 30, 0, 59)
        return self.levels[self.labels, k] + self.slopes[self.labels, k] * (
            z - mesh.LEV[k]
        )

    def currents(self, z):
        return self.evaluate(z[self.left]) - self.evaluate(z[self.right])

    def scatter(self, q):
        return np.bincount(self.left, q, minlength=self.n) - np.bincount(
            self.right, q, minlength=self.n
        )

    def checks(self, counts):
        z = np.linspace(-2.8, 2.8, self.size)
        jump = self.evaluate(z) - self.evaluate(-z)
        assert (
            np.all((z * jump) >= 0.0)
            and max(abs(self.evaluate(z) - self.evaluate(z))) == 0.0
        )
        t = np.argmax(counts > 0, axis=1)
        limit = mesh.LEV[t]
        assert np.max(abs(self.evaluate(limit))) < 1.0e-10
        assert np.max(abs(self.evaluate(limit - 0.0001))) < 1.0e-10
        z = 1.82 * np.sin(np.arange(self.n) * 0.01)
        q = self.currents(z)
        drag = (z[self.left] - z[self.right]) * q
        div = self.scatter(q)
        assert np.min(drag) > -1.0e-6 and abs(div.sum()) < 1.0e-6
        assert np.isclose(z @ div, drag.sum(), rtol=1e-12)
        h = np.array([0.0, 0.2, 1.0])
        cross = potential(h, 0.1) - potential(-h, 0.1)
        assert cross[0] == 0 and cross[2] > cross[1] > 0
        assert np.all(cross == -(potential(-h, 0.1) - potential(h, 0.1)))
        assert max(abs(self.currents(np.full(self.n, 2.24)))) < 1.0e-10
        dh = 0.001 * (1.0 + np.cos(np.arange(self.n) * 0.07))
        mismatch = self.tangent @ dh - self.scatter(self.currents(dh))
        assert max(abs(mismatch)) < 1.0e-6
        return {
            "budget_m3s": div.sum(),
            "min_power_W": 9810 * min(drag),
            "first_wet_test": cross.tolist(),
            "tangent_error_m3s": max(abs(mismatch)),
        }


def verify_path():
    terrain = np.array(
        [[-4.0, 0.8, 0.8, -2.4], [-2.0, -0.9, 0.9, -0.8], [-0.7, -0.8, -0.4, -0.5]]
    )
    owner = np.zeros_like(terrain, int)
    owner[0, -1] = 1
    h = crest(terrain, owner, terrain < -3)
    assert h[0, -1] == np.inf and h[1, -1] == -0.4 and h[2, 1] == -0.8
    assert h[0, 1] == 0.8 and h[1, 2] == 0.9


def prepare():
    lock = frozen("spill")
    verify_path()
    assert not Path("saddles.json").exists()
    bed = paths.surveyed_bed()
    assigned = mesh.owners(bed, THRESHOLD)
    all_data = {}
    for dx in GRIDS:
        g = physical(dx).grid
        owner = paths.label_owners(dx, assigned)
        contacts, counts, report = gather(bed, owner, assigned[1])
        old = np.round(g.area / g.depth / STEP).astype(int)
        assert old.sum() == report["existing_borders"]
        trial = Overfall(contacts, counts, len(g.storage))
        report.update(checks=trial.checks(counts))
        dest = WORK / f"saddles-{dx}.npz"
        assert not dest.exists()
        np.savez_compressed(dest, pairs=contacts, counts=counts)
        report.update(file=dest.name, sha256=digest(dest))
        all_data[dx] = report
        print(dx, report, flush=True)
    H.save("saddles", {"identity": lock, "grids": all_data})


def load(dx):
    desc = read("saddles.json")
    assert desc["identity"] == frozen("spill")
    info = desc["grids"][str(dx)]
    path = WORK / info["file"]
    assert path.name == f"saddles-{dx}.npz" and digest(path) == info["sha256"]
    with np.load(path, allow_pickle=False) as d:
        return Overfall(d["pairs"], d["counts"], len(physical(dx).grid.storage))


if __name__ == "__main__":
    assert len(sys.argv) == 1
    prepare()
