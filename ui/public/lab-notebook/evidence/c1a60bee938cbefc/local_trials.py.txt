"""Evaluate predeclared policies without changing a boundary or a gauge."""

import sys
from unittest.mock import patch
import numpy as np
import replay_tide as rt
import research_start
from reach_policy import Policy, REACHES
from breach import HERE, save
from pocket import Pocket, mix
from trace_routes import capture, finish
from dataclasses import replace

SLOW = 1679327.2817922619


class Pump(Pocket):
    """A slow exchange gated by tidal flushing or flooding of the pool."""

    def __init__(self, tr, j, method, past, dt):
        super().__init__(tr, j, SLOW, method)
        self.direction = 1 if method == "fill" else -1
        inc = np.diff(past.astype(float)) * self.direction
        self.daily = np.maximum(inc, 0).sum() * 86400 / (len(inc) * dt)
        assert self.daily > 0

    def advance(self, w):
        tr, p = self.tr, self.p
        vp = np.array(w.pool_volume, dtype=float, copy=True)
        total = vp[p]
        sweep = max(0.0, (total - tr.vp[p]) * self.direction)
        turnover = sweep * self.slow / (25 * self.daily)
        assert min(total, tr.vp[p]) > self.slow and tr.cp[p] == self.combined
        vp[p] -= self.slow
        fast = vp[p]
        tr.vp[p] -= self.slow
        tr.cp[p] = self.port
        count = self.original(replace(w, pool_volume=vp))
        before = tr.cp[p] * fast + self.north * self.slow
        self.port, self.north = mix(tr.cp[p], self.north, fast, self.slow, turnover)
        after = self.port * fast + self.north * self.slow
        self.err = max(self.err, abs(after - before) / max(1.0, before))
        assert min(self.port, self.north) >= 0 and self.err < 1.0e-12
        tr.vp[p] = total
        self.combined = tr.cp[p] = after / total
        self.history.append((self.port, self.north, total, turnover))
        return count


def start(c):
    with patch.object(rt, "initialize", research_start.initialize):
        return rt.start(c)


def run(c, arm):
    st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock, *_ = st
    opts = {}
    notes = {}
    if arm in ("fill", "drain"):
        p = g.pool_names.index("liberty")
        obj = Pump(tr, p, arm, w.pool_volume[: i + 1, p], g.dt)
    elif arm == "route":
        log, table = capture(tr, g)
    else:
        channels = (51,) if arm == "antioch" else REACHES
        obj = Policy(tr, [g.channel_ids.index(x) for x in channels], arm)
        notes["channels"] = channels
    low = float("inf")

    def audit(k, q, *_):
        nonlocal low
        for a in (q.c, q.cn, q.cp):
            assert np.isfinite(a).all()
            low = min(low, float(a.min()))

    rr, y, _, b = rt.qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=audit)
    notes.update(rt.validate(c, st, proof, rr, y, b, low))
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(z["t"], clock[rr])
        maximum = float(np.max(abs(z["y"] - y)))
    notes["max_change"] = maximum
    if arm in ("one", "baseline", "route"):
        assert maximum == 0
    if arm == "route":
        opts = finish(log, table)
    elif arm in ("fill", "drain"):
        notes.update(mixing_residual=obj.err, daily=obj.daily)
        opts["history"] = np.asarray(obj.history)
    else:
        assert obj.calls == last - i and obj.steps >= obj.calls
        notes.update(
            substeps=obj.steps,
            step_error=obj.step_error,
            peak_contrast=obj.peak,
            water_mismatch=obj.water,
        )
    np.savez_compressed(HERE / (c + "-" + arm + ".npz"), y=y, t=clock[rr], **opts)
    save(c + "-" + arm + ".json", notes)
    print(c, arm, maximum, notes["residual"])


if __name__ == "__main__":
    for a in sys.argv[2:]:
        run(sys.argv[1], a)
