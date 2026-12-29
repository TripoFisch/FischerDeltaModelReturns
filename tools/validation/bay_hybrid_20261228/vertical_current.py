"""Hold the section's true end flows fixed while allowing bed currents to lag."""

import sys
import os
from pathlib import Path
import numpy as np
from unittest.mock import patch
from dataclasses import replace
import lanes
from sensor import Meter
from local_trials import start, rt, HERE, save


def response(velocity, depth, n, dt):
    friction = np.sqrt(9.81) * n * abs(velocity) * depth ** (-1 / 6)
    return -np.expm1(-dt * friction / depth)


class Adjust(Meter):
    def __init__(self, tr, g, mode):
        with patch.dict(lanes.SITES, {"emmaton": ("EMM",)}):
            super().__init__(tr, g, "emmaton", mode if mode != "delay" else "memory")
        self.method = mode
        self.logs = []
        self.ledger = []
        if mode == "delay":
            self.direct = self.step
            self.step = self.lag
        self.flow = None

    def lag(self, w):
        q = w.q_end.copy()
        for j, (idx, area, weight, width, _, __, n) in self.rows.items():
            total = q[idx].sum(axis=0)
            mid = total.mean()
            channel_area = w.volume[idx].sum() / self.old.length[j]
            depth = channel_area / width
            equilibrium = mid * weight[3:]
            a = response(mid / channel_area, depth, n, w.dt)
            assert 0 <= a <= 1
            if self.flow is None:
                self.flow = equilibrium
            self.flow = self.flow + a * (equilibrium - self.flow)
            change = self.flow - equilibrium
            q[idx[3:]] += change[:, None]
            q[idx[:3]] -= change[:, None]
            top, bottom = q[idx[:3]].sum(0).mean(), q[idx[3:]].sum(0).mean()
            err = max(
                abs(q[idx].sum(0) - total).max(),
                abs(np.diff(w.q_end[idx] - q[idx], axis=1)).max(),
            )
            assert err < 1.0e-8
            self.ledger.append((mid, top, bottom, depth, a, err))
        return self.direct(replace(w, q_end=q))


def trial(c, mode):
    st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock, *_ = st
    j = next(k for name, k, _ in obs if name == rt.EMM)
    s = next(r for r in obs if r[0] == rt.EMM)
    zone = Adjust(tr, g, mode)
    low = float("inf")

    def audit(t, q, *_):
        nonlocal low
        for a in (q.c, q.cp, q.cn):
            assert np.isfinite(a).all()
            low = min(low, float(a.min()))

    rr, y, _, b = rt.qd.run(
        w, src, g, i, last, obs + [s], every=3, start=tr, tally=audit
    )
    assert np.all(y[:, -1] == y[:, obs.index(s)])
    y = y[:, :-1]
    t = clock[rr]
    log = np.array(zone.logs).reshape(len(t), 2, 6)
    weights = zone.rows[j][1]
    assert len(zone.ledger) == last - i if zone.method == "delay" else not zone.ledger
    if mode == "memory":
        with np.load(Path(os.environ["OLD"]) / (c + "-memory.npz")) as z:
            np.testing.assert_array_equal(y, z["y"])
            np.testing.assert_array_equal(log[:, 0], z["logs"][:, 0])
    notes = rt.validate(c, st, proof, rr, y, b, low)
    notes.update(lateral=zone.worst, peak=zone.peak)
    tag = c + "-column" + mode
    np.savez_compressed(
        HERE / (tag + ".npz"),
        t=t,
        y=y,
        logs=log[:, 0],
        weights=weights,
        ledger=np.array(zone.ledger),
    )
    save(tag + ".json", notes)
    print(c, mode, notes["residual"])


if __name__ == "__main__":
    for a in sys.argv[2:]:
        trial(sys.argv[1], a)
