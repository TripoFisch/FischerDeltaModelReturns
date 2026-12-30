"""Read-only, substep ledger on the unmodified sediment replay."""

from contextlib import contextmanager
from unittest.mock import patch

import numpy as np

PORTS = ("117", "120", "121", "264", "franks_tract", "other")


def fractions(sources, total, delivery):
    """All donor shares use the solved instantaneous completely mixed junction."""
    return sources * delivery / total if total > 1e-9 else np.zeros_like(sources)


def outside(w, index, prefix):
    def get(suffix):
        x = getattr(w, prefix + suffix)
        return float(x[index]) if x is not None else 0.0

    supply = get("inflow")
    return (
        max(0.0, supply),
        max(0.0, -supply) + get("outflow"),
        get("load") / 1000.0 if supply > 0 else 0.0,
    )


class Audit:
    def __init__(self, g, clock, issue):
        net = g.net
        self.clock = clock
        self.issue = issue
        self.rec = 1
        self.j = g.node_ids.index(102)
        self.p = g.pool_names.index("franks_tract")
        self.openings = np.where(net.open_pool == self.p)[0]
        self.junctions = net.open_node[self.openings]
        self.open_nodes = [int(g.node_ids[i]) for i in self.junctions]
        self.which = self.open_nodes.index(102)
        ends = {
            str(g.channel_ids[i % len(net.up)]): i
            for i in np.flatnonzero(net.end_node == self.j)
        }
        assert set(ends) == set(PORTS[:4]) and not net.is_boundary[self.j]
        assert not any(self.j in b.bank_node for b in net.basins)
        assert np.sum(net.open_node == self.j) == 1
        self.ix = [ends[s] for s in PORTS[:4]]
        self.mouth = np.zeros((len(clock), 6, 8))
        self.pool = np.zeros((len(clock), len(self.open_nodes) + 1, 4))
        self.stock = np.zeros((len(clock), 2))
        self.peaks = np.zeros(4)

    def run(self, tr, w, original):
        self.rec += 1
        assert tr.split is None and tr.tidal_return is None
        self.tr = tr
        r = self.rec
        active = self.clock[r] > self.issue
        if active:
            self.w = w
            tr.split = self
        try:
            n = original(tr, w)
        finally:
            tr.split = None
        self.stock[r] = [tr.vp[self.p], tr.vp[self.p] * tr.cp[self.p] / 1000.0]
        return n

    def route(self, rate, flow, total, face, mixed, dt):
        """Positive into node 102 at every mouth. For pool output positive into pool."""
        j = self.j
        p = self.p
        r = self.rec
        c = mixed[j] / 1000.0
        q = flow[self.ix]
        add = np.maximum(q, 0.0)
        sub = np.maximum(-q, 0.0)
        poolq = self.w.opening_flow[self.openings].astype(float)
        incoming = np.maximum(poolq, 0.0)
        outgoing = np.maximum(-poolq, 0.0)
        a = self.pool[r]
        a[:-1, 0] += incoming * dt
        a[:-1, 1] += outgoing * dt
        a[:-1, 2] += incoming * mixed[self.junctions] * dt / 1000.0
        a[:-1, 3] += outgoing * self.tr.cp[p] * dt / 1000.0
        pin, pout, pload = outside(self.w, p, "pool_")
        a[-1] += dt * np.array([pin, pout, pload, pout * self.tr.cp[p] / 1000.0])
        ni, no, nl = outside(self.w, j, "node_")
        k = self.which
        src = np.array([*add, outgoing[k], ni])
        dst = np.array([*sub, incoming[k], no])
        mass = np.array(
            [*(add * face[self.ix] / 1000.0), outgoing[k] * self.tr.cp[p] / 1000.0, nl]
        )
        log = self.mouth[r]
        inflow = total[j]
        fwd = fractions(np.column_stack((src, mass)), inflow, dst[0])
        back = fractions(dst, inflow, src[0])
        log[:, 0] += dt * src
        log[:, 1] += dt * dst
        log[:, 2] += dt * mass
        log[:, 3] += dt * dst * c
        log[:, 4:6] += dt * fwd
        log[:, 6] += dt * back
        log[:, 7] += dt * back * face[self.ix[0]] / 1000.0
        defects = [
            src.sum() - inflow,
            mass.sum() - c * inflow,
            fwd[:, 0].sum() - dst[0],
            fwd[:, 1].sum() - dst[0] * c,
        ]
        self.peaks = np.maximum(self.peaks, np.abs(defects))

    def save(self, path):
        assert self.rec == len(self.clock) - 1
        sel = self.clock > self.issue
        if np.max(self.peaks) > 1e-7:
            raise ValueError(f"Node inflow audit {self.peaks}")
        for a in [self.mouth, self.pool, self.stock]:
            assert np.isfinite(a).all() and a.min() >= -1e-10
        np.savez(
            path,
            t=self.clock[sel],
            mouth=self.mouth[sel],
            pool=self.pool[sel],
            stock=self.stock[self.clock >= self.issue],
            nodes=self.open_nodes,
            peaks=self.peaks,
        )


@contextmanager
def observe(g, clock, issue, out, date):
    from fdmr_plugins.dsm2 import qual_driver as qd

    a = Audit(g, clock, issue)
    old = qd.Transport.step
    with patch.object(qd.Transport, "step", lambda tr, w: a.run(tr, w, old)):
        yield
    a.save(out / (date + "-node.npz"))
