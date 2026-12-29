"""Test separation by donor and by travel order independently."""

import os, sys
from pathlib import Path
import numpy as np
import replay_tide as rt
from local_trials import start
from reach_policy import Policy
from sherman import SCR, save

ARMS = {"zero": 0.0, "north": 1.0, "partial": 0.5, "opposite": -1.0}
BRANCHES = (283, 299, 284, 300, 51)


class Shoreline:
    """At a four-way node, pair two banks without creating water or salt."""

    def __init__(self, tr, g, strength):
        net = g.net
        k = self.node = g.node_ids.index(461)
        self.ends = ends = np.flatnonzero(net.end_node == k)
        self.cells = net.end_cell[ends]
        assert (
            not net.is_boundary[k]
            and k not in net.open_node
            and k not in g.qext_at[~g.qext_pool]
        )
        assert all(k not in b.bank_node for b in net.basins)
        ids = [g.channel_ids[i % len(g.channel_ids)] for i in ends]
        assert len(ids) == 4 and set(ids) == {50, 51, 283, 284}
        self.bank = np.array([x in (283, 284) for x in ids])
        self.strength = strength
        assert -1 <= strength <= 1
        self.active = self.signed = self.amount = self.peak = 0.0
        self.count = 0
        self.other = tr.split
        if self.other is not None:
            assert (
                self.other.node != k and not np.isin(self.cells, self.other.cells).any()
            )
        tr.split = self

    def route(self, rate, inflow, total, face, mixed, dt):
        if self.other is not None:
            self.other.route(rate, inflow, total, face, mixed, dt)
        self.count += 1
        if self.strength == 0:
            return
        q = inflow[self.ends]
        entering = q > 1e-8
        leaving = q < -1e-8
        if entering.sum() != 2 or leaving.sum() != 2 or sum(self.bank[entering]) != 1:
            return
        # Index the incoming and outgoing north and main-channel streams.
        i, j = [
            np.flatnonzero(entering & (self.bank == b)).item() for b in (True, False)
        ]
        a, b = [
            np.flatnonzero(leaving & (self.bank == bank)).item()
            for bank in (True, False)
        ]
        f = q[i] / total[self.node]
        assert 0 < f < 1
        ca, cb = face[self.ends[[i, j]]]
        u, v = -q[a], -q[b]
        # Transfer a volume of north-bank water from outlet b to a
        # against an equal volume of main-channel water from a to b.
        size = self.strength * (
            min(u * (1 - f), v * f) if self.strength > 0 else min(u * f, v * (1 - f))
        )
        change = size * (ca - cb)
        delta = np.array([change, -change])
        implied = mixed[self.node] + delta / [u, v]
        assert (
            implied.min() >= min(ca, cb) - 1e-7 and implied.max() <= max(ca, cb) + 1e-7
        )
        assert delta.sum() == 0
        rate[self.cells[[a, b]]] += delta
        self.active += dt
        self.amount += abs(change) * dt
        self.signed += change * dt
        self.peak = max(self.peak, abs(size))


class Fading(Policy):
    """Lose contrast on the distance of one separating island."""

    def finish(self, m, vol, flux, node):
        super().finish(m, vol, flux, node)
        # One e-fold across 284. Exchange acts only within cells.
        u = 0.5 * (abs(self.ql) + abs(self.qr)) * self.h / vol[self.cells]
        decay = np.exp(
            -u
            * (self.net.length / self.net.n)[self.net.channel_of[self.cells]]
            / self.distance
        )
        mean = (self.a + self.b) * 0.5
        self.a = mean + decay * (self.a - mean)
        self.b = mean + decay * (self.b - mean)
        assert np.max(abs((self.a + self.b) * 0.5 - mean)) < 1e-8


def run(c, arm):
    st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock, *_ = st
    if arm in ARMS:
        obj = Shoreline(tr, g, ARMS[arm])
    else:
        assert arm in ("baseline", "flat", "ordered", "fade")
        policy = Fading if arm == "fade" else Policy
        obj = policy(
            tr,
            [g.channel_ids.index(n) for n in BRANCHES],
            "ordered" if arm == "fade" else arm,
        )
        obj.distance = float(g.net.length[g.channel_ids.index(284)])
    low = float("inf")

    def audit(k, q, *_):
        nonlocal low
        for a in (q.c, q.cn, q.cp):
            assert np.isfinite(a).all()
            low = min(low, float(a.min()))

    rr, y, _, b = rt.qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=audit)
    evidence = rt.validate(c, st, proof, rr, y, b, low)
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(z["t"], clock[rr])
        maximum = float(np.max(abs(z["y"] - y)))
    evidence["peak_change"] = maximum
    if arm in ("baseline", "zero"):
        assert maximum == 0
    if arm in ARMS:
        assert obj.count >= last - i
        evidence.update(
            active_hours=obj.active / 3600,
            net=obj.signed,
            gross=obj.amount,
            peak_swap=obj.peak,
        )
    else:
        assert obj.calls == last - i and obj.steps >= obj.calls
        evidence.update(
            distance=obj.distance,
            max_local_error=obj.step_error,
            substeps=obj.steps,
            peak=obj.peak,
            drift=obj.water,
        )
    np.savez_compressed(SCR / (c + "-" + arm + ".npz"), y=y, t=clock[rr])
    save(c + "-" + arm + "-checks.json", evidence)
    print(
        c, arm, maximum, evidence["residual"], evidence.get("active_hours"), flush=True
    )


if __name__ == "__main__":
    case = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / case)
    for key in sys.argv[2:]:
        run(case, key)
