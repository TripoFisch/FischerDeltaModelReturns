"""Listen to the actual transport substeps, including the Railroad Cut split."""

import sys

import numpy as np

from replay_tide import CH, HERE, TARGET, WEST, qd, save, start, validate


class Ports:
    def __init__(self, tr, g):
        self.tr = tr
        net = tr.net
        self.step0 = tr.step
        self.split = tr.split
        self.ids = np.array([g.channel_ids.index(ch) for ch in CH])
        ends = np.r_[net.up[self.ids], net.down[self.ids]]
        assert len(set(ends)) == len(ends)
        self.index = np.flatnonzero(np.isin(net.end_node, ends))
        self.keys = [
            (g.node_ids[net.end_node[p]], g.channel_ids[p % len(net.n)])
            for p in self.index
        ]
        self.dest = {g.node_ids[n]: c for n, c in zip(ends, CH * 2, strict=True)}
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


def run(case):
    st, proof, obs, _log = start(case)
    w, src, g, issue, last, tr, clock, given, _held, history, previous = st
    audit = Ports(tr, g)
    watches = []
    for ch, k in zip(CH, audit.ids, strict=True):
        _name, j, x = next(s for s in obs if s[0] == TARGET[ch])
        assert j == k
        watches.append(
            [
                int(ch),
                int(g.node_ids[g.net.up[k]]),
                int(g.node_ids[g.net.down[k]]),
                float(x),
                float(g.net.length[k]),
                int(g.net.n[k]),
            ]
        )
    meters = {}
    for j, (site, k, x) in enumerate(given):
        good = np.isfinite(previous[:, j])
        if good.any():
            meters[site] = [
                int(g.channel_ids[k]),
                int(good.sum()),
                float(previous[good, j].mean()),
                float(history[good, k].mean()),
            ]
    low = float("inf")

    def check(i, q, *_):
        nonlocal low
        assert np.isfinite(q.c).all() and np.isfinite(q.cp).all()
        low = min(low, float(q.c.min()), float(q.cp.min()))

    rr, y, _, b = qd.run(w, src, g, issue, last, obs, every=3, start=tr, tally=check)
    info = validate(case, st, proof, rr, y, b, low)
    with np.load(WEST / (case + "-bounded.npz")) as f:
        delta = float(np.max(np.abs(y - f["y"])))
        assert delta < 1e-5
    info.update(
        max_difference=delta,
        stations=watches,
        inputs=meters,
        issue=int(clock[issue]),
        sample_step=300,
    )
    save(case + "-control.json", info)
    assert len(audit.log) == last - issue and g.dt == 300
    np.savez_compressed(
        HERE / (case + "-ports.npz"),
        keys=audit.keys,
        ports=audit.log,
        sizes=audit.sizes,
        t=clock[issue + 1 : last + 1],
    )
    print(case, "reference", delta, low, b["unaccounted"])


if __name__ == "__main__":
    run(sys.argv[1])
