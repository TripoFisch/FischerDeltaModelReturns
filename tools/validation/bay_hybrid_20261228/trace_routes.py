"""Log the actual directed water and EC inventory delivered at every branch.

Adapted from the earlier probe.Ports. Both sides of every monitored junction
are accumulated once, even where branches share an endpoint.
"""

import numpy as np

CH = (106, 144, 117, 310, 309, 430, 495)


class Ports:
    def __init__(self, tr, g):
        self.tr = tr
        net = tr.net
        self.step0 = tr.step
        self.split = tr.split
        self.ids = np.array([g.channel_ids.index(ch) for ch in CH])
        ends = np.r_[net.up[self.ids], net.down[self.ids]]

        self.index = np.flatnonzero(np.isin(net.end_node, ends))
        self.keys = [
            (g.node_ids[net.end_node[p]], g.channel_ids[p % len(net.n)])
            for p in self.index
        ]

        self.columns = np.zeros((len(self.keys), 4))
        self.log = []
        self.sizes = []
        tr.step = self.step

    def step(self, w):
        self.columns.fill(0.0)
        self.tr.split = self
        try:
            n = self.step0(w)
        finally:
            self.tr.split = self.split
        self.log.append(self.columns.copy())
        self.sizes.append(self.tr.v[self.tr.net.first[self.ids]].copy())
        return n

    def route(self, rate, flow, total, face, mixed, dt):
        idx = self.index
        q = dt * flow[idx]
        into = q.clip(min=0)
        draw = (-q).clip(min=0)
        load = draw * mixed[self.tr.net.end_node[idx]]
        if self.split is not None:
            a, _b = self.split.cells
            before = rate[a]
            self.split.route(rate, flow, total, face, mixed, dt)
            delta = dt * (rate[a] - before)
            if delta:
                j, k = self.split.ports[1:]
                load[np.flatnonzero(idx == j)] += delta
                load[np.flatnonzero(idx == k)] -= delta
        self.columns += np.stack((into, into * face[idx], draw, load), axis=1)


def capture(tr, g):
    logger = Ports(tr, g)
    return logger, np.array(
        [
            [c, g.node_ids[tr.net.up[j]], g.node_ids[tr.net.down[j]]]
            for c, j in zip(CH, logger.ids, strict=True)
        ]
    )


def finish(log, table):
    return dict(ports=np.array(log.log), keys=np.array(log.keys), channels=table)
