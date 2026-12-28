"""Infer the divided interior of Holland Cut, leaving the shared ends mixed."""

import itertools
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from run_grouped import identity

HERE = Path(__file__).resolve().parent


def survey():
    from terrain import terrain

    # Digitised troughs on the west and east sides of the high ground.
    # Coordinates in metres within the UTM zone 10 window. Stop before
    # the side channel entering at the southern junction and the north fan.
    anchors = np.array(
        [
            [8030, 565, 666],
            [8380, 516, 606],
            [8680, 467, 624],
            [8980, 429, 610],
            [9180, 398, 527],
            [9380, 363, 555],
            [9680, 320, 665],
            [9850, 302, 650],
            [10000, 282, 640],
        ]
    )
    yr = np.arange(8030, 10001, 10)
    x, y = np.meshgrid(np.arange(125, 830, 2), yr)
    z, ok = terrain(x + 624000, y + 4200000, 20)
    lines = np.column_stack(
        [np.interp(yr, anchors[:, 0], anchors[:, j]) for j in (1, 2)]
    )
    delta = np.diff(lines, axis=0)
    distance = np.sum(np.hypot(delta, 10.0), axis=0)
    rows = []
    for k, (a, b) in enumerate(lines):

        def high(left, right, k=k):
            mask = ok[k] & (x[k] >= left) & (x[k] <= right)
            assert mask.sum() > 0
            return int(np.argmax(np.where(mask, z[k], -np.inf)))

        # First ridge beyond each trough, not the agricultural drainage
        # canal on the far side of the west levee.
        left = high(a - 80, a - 22)
        right = high(b + 24, b + 83)
        divide = high(a + 18, b - 18)
        if min(z[k, left], z[k, right]) < 1.5 or not ok[k, left : right + 1].all():
            continue
        row = {
            "y": int(yr[k]),
            "crest": float(z[k, divide]),
            "x": [int(x[k, j]) for j in [left, divide, right]],
        }
        for level in (1.0, 1.7):
            weights = []
            for lo, hi in [(left, divide), (divide, right)]:
                h = np.maximum(0.0, level - z[k, lo : hi + 1].astype(float))
                weights.append([float(np.trapezoid(h**e, dx=2)) for e in (1.0, 5 / 3)])
            row[str(level)] = weights
        rows.append(row)
    assert len(rows) >= 0.65 * len(yr)
    result = {
        "raw_count": len(yr),
        "profiles": rows,
        "lengths": distance.tolist(),
        "anchors": anchors.tolist(),
    }
    for level in (1.0, 1.7):
        A, K = np.mean([row[str(level)] for row in rows], axis=0).T
        # Integrated volume scales with path length. At a common head
        # difference, conveyance scales inversely with its square root.
        v = A * distance
        q = K / np.sqrt(distance)
        result[str(level)] = {
            "area": (v / v.sum()).tolist(),
            "flow": (q / q.sum()).tolist(),
            "high": sum(r["crest"] >= level for r in rows),
        }
    return result


class Holland:
    """Parallel axial paths, with a common end at each side of the islands."""

    def __init__(self, tr, g, mode, level):
        body = json.loads((HERE / "paths.json").read_bytes())
        self.a = np.array(body[str(level)]["area"])
        self.k = np.array(body[str(level)]["flow"]) if mode != "neutral" else self.a
        self.j = j = g.channel_ids.index(117)
        self.tr = tr
        self.original = tr.step
        self.at = tr.at
        self.more = len(tr.net.n)
        self.ready = False
        self.counts = np.zeros(2)
        tr.step = self.step
        tr.at = self.sample
        n = tr.net.n[j]
        b = body["profiles"]
        # Reach endpoints span northing 7441 to 10245. Use the median
        # dividing elevation within each axial cell of the existing solver.
        edges = np.linspace(7441, 10245, n + 1)
        self.crest = np.full(n, -np.inf)
        for i, (lo, hi) in enumerate(itertools.pairwise(edges)):
            heights = [r["crest"] for r in b if lo <= r["y"] < hi]
            if len(heights) >= 10:
                self.crest[i] = np.median(heights) if mode == "connect" else np.inf
        self.level = level

    def activate(self):
        tr, j = self.tr, self.j
        n = tr.net

        def extra(x):
            return np.r_[x, x[j]]

        new = replace(
            n,
            up=extra(n.up),
            down=extra(n.down),
            length=extra(n.length),
            dispersion=extra(n.dispersion),
        )
        old = tr.mass()
        c = np.arange(n.first[j], n.last[j] + 1)
        self.cells = np.column_stack([c, n.cells + np.arange(len(c))])
        tr.c = np.r_[tr.c, tr.c[c]]
        tr.v = np.r_[tr.v, tr.v[c] * self.a[1]]
        tr.v[c] *= self.a[0]
        tr.net = new
        new.parent_ports = identity(new, [[j, self.more]])
        if getattr(tr.split, "ports", None) is not None:
            assert j not in [k % self.more for k in tr.split.ports]
            tr.split.ports = tuple(k + int(k >= self.more) for k in tr.split.ports)
            assert tuple(new.end_cell[list(tr.split.ports[1:])]) == tr.split.cells
        assert tr.tidal_return is None and not tr.variance
        assert abs(tr.mass() - old) < 1e-12 * old
        self.ready = True

    def sample(self, j, x, **kw):
        if self.ready and j == self.j:
            return float(self.a @ [self.at(k, x, **kw) for k in (j, self.more)])
        return self.at(j, x, **kw)

    def step(self, w):
        if not self.ready:
            self.activate()
        j = self.j
        v = np.r_[w.volume.astype(float), float(w.volume[j]) * self.a[1]]
        v[j] *= self.a[0]
        q = np.pad(w.q_end.astype(float), ((0, 1), (0, 0)))
        mid = q[j].mean()
        q[[j, -1]] = self.a[:, None] * (q[j] - mid) + self.k[:, None] * mid
        assert np.max(abs(q[[j, -1]].sum(0) - w.q_end[j])) < 1.0e-8
        assert abs(v[j] + v[-1] - w.volume[j]) < 1.0e-7
        n = self.original(replace(w, q_end=q, volume=v))
        # At the common ends or across an overtopped crest, homogenize
        # the two strips as an upper limit on exchange. Retain separate
        # water and momentum. This does not generate a lateral discharge.
        shared = self.cells[self.crest < self.level]
        now = self.tr.c[shared]
        self.tr.c[shared] = (now @ self.a)[:, None]
        change = float(((now - self.tr.c[shared]) * self.tr.v[shared]).sum())
        assert abs(change) < 1e-10 * max(float((now * self.tr.v[shared]).sum()), 1.0)
        return n


if __name__ == "__main__":
    (HERE / "paths.json").write_text(
        json.dumps(survey(), indent=2, allow_nan=False) + "\n"
    )
