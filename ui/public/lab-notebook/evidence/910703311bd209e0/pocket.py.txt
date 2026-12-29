"""Split a volume out of one mixed pool, leaving all external ports mobile."""

import os
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import replay_tide as rt
import research_start

import cache_hypothesis as lib
from trial_water import HERE, save


def volume():
    z, _, m2, _ = lib._terrain(Path(os.environ["RESEARCH"]), (322,))
    rows = np.where(np.isfinite(z))[0]
    north = z[: (int(rows.min()) + int(rows.max()) + 1) // 2]
    return float(m2 * np.maximum(0.0, lib.MLLW - north[np.isfinite(north)]).sum())


def mix(a, b, fast, slow, turnover):
    """Exact two-box concentration update for a bidirectional exchange volume."""
    mean = (fast * a + slow * b) / (fast + slow)
    gap = (a - b) * np.exp(-turnover * (1 / fast + 1 / slow))
    return mean + slow / (fast + slow) * gap, mean - fast / (fast + slow) * gap


class Pocket:
    def __init__(self, tr, index, slow, method):
        self.tr, self.p, self.slow, self.method = tr, index, slow, method
        self.port = self.north = self.combined = tr.cp[index]
        self.original = tr.step
        tr.step = self.advance
        self.err = 0.0
        self.history = []

    def advance(self, w):
        tr, p, slow = self.tr, self.p, self.slow
        v0 = tr.vp[p]
        vp = np.array(w.pool_volume, dtype=float, copy=True)
        total = vp[p]
        assert min(total, v0) > slow > 0 and tr.cp[p] == self.combined
        # For the regular solver the channels see only the fast pool.
        vp[p] -= slow
        fast = vp[p]
        tr.cp[p] = self.port
        tr.vp[p] -= slow
        n = self.original(replace(w, pool_volume=vp))
        water = (
            abs(total - v0)
            if self.method == "pulse"
            else w.dt * slow / (86400 * (25 if self.method == "remote" else 5))
        )
        before = fast * tr.cp[p] + slow * self.north
        self.port, self.north = mix(tr.cp[p], self.north, fast, slow, water)
        assert min(self.port, self.north) >= 0
        after = fast * self.port + slow * self.north
        self.err = max(self.err, abs(after - before) / max(1.0, before))
        assert self.err < 1e-12
        # Report the combined inventory at all external mass checks.
        tr.vp[p] = total
        self.combined = tr.cp[p] = after / total
        self.history.append((self.port, self.north, total, water))
        return n


def run(case, method, slow):
    with patch.object(rt, "initialize", research_start.initialize):
        st, proof, obs, _ = rt.start(case)
    w, src, g, i, last, tr, clock, *_ = st
    pocket = Pocket(tr, g.pool_names.index("liberty"), slow, method)
    low = float("inf")

    def audit(j, q, *_):
        nonlocal low
        for v in (q.c, q.cp, q.cn):
            assert np.isfinite(v).all()
            low = min(low, float(v.min()))

    rr, y, _, b = rt.qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=audit)
    d = rt.validate(case, st, proof, rr, y, b, low)
    a = np.array(pocket.history)
    assert len(a) == last - i
    d.update(
        slow_m3=slow,
        step_residual=pocket.err,
        max_split=float(abs(a[:, 0] - a[:, 1]).max()),
        minimum_mobile=float(a[:, 2].min() - slow),
    )
    d["changed"] = bool(np.any(y != np.load(rt.HERE / (case + "-margin.npz"))["y"]))
    save(case + "-" + method + ".json", d)
    np.savez_compressed(
        HERE / (case + "-" + method + ".npz"), t=clock[rr], y=y, history=a
    )
    print(case, method, slow, d["step_residual"], d["residual"])


if __name__ == "__main__":
    slow = volume()
    for arm in ("remote", "near", "pulse"):
        run(sys.argv[1], arm, slow)
