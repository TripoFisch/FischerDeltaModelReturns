"""Track signed transfers at each opening, including actual transport substeps."""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


class Ledger:
    def __init__(self, tr, g):
        self.geom = json.loads((HERE / "sectors.json").read_bytes())
        self.pool = g.pool_names.index("franks_tract")
        self.ports = np.flatnonzero(tr.net.open_pool == self.pool)
        self.nodes = tr.net.open_node[self.ports]
        assert [g.node_ids[i] for i in self.nodes] == self.geom["nodes"]
        self.east = np.array(self.geom["east"], dtype=int)
        self.prev = tr.cp[self.pool] * tr.vp[self.pool]
        self.history = []
        self.balance = []
        self.start = tr.cp[self.pool]

    def supply(self, donor, cp):
        self.mean = cp[self.pool]

    def advance(self, h, k, s, of, cn, donor, p_in, p_load, p_out, a, b, m):
        p = self.pool
        if k == 0:
            self.ledger = np.zeros((len(self.ports), 4))
            self.lateral = np.zeros(2)
            self.start_vol = a[p]
        q = of[self.ports]
        arrive = np.maximum(0, q) * h
        leave = np.maximum(0, -q) * h
        self.ledger += np.column_stack(
            [arrive, arrive * cn[self.nodes], leave, leave * donor[self.ports]]
        )
        local = (p_load[p] if p_in[p] > 0 else p_in[p] * self.mean) - p_out[
            p
        ] * self.mean
        self.lateral += np.array([p_in[p] - p_out[p], local]) * h
        if k + 1 == s:
            self.history.append(self.ledger)
            self.balance.append([self.start_vol, b[p], self.prev, m[p], *self.lateral])
            self.prev = m[p]


def verify(history, balance):
    v0, v1, m0, m1, local_water, local_load = balance.T
    vi, mi, vo, mo = history.sum(axis=1).T
    residual = m1 - m0 - (mi - mo + local_load)
    assert np.abs(residual).sum() < 1e-7 * (mi + mo).sum()
    return {
        "relative_mass": float(np.abs(residual).sum() / (mi + mo).sum()),
        "relative_water": float(
            np.abs(v1 - v0 - (vi - vo + local_water)).sum() / (vi + vo).sum()
        ),
        "net_lateral_m3": float(local_water.sum()),
        "net_lateral_load": float(local_load.sum()),
        "volume_m3": [float(v0.min()), float(v0.max())],
    }
