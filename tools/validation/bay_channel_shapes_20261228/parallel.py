"""Paired watercourses through Victoria / North Canal, keeping farm fluxes."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("neutral", "join", "apart", "join0", "apart0")


class Parallel:
    def __init__(self, tr, g, mode):
        self.active = False
        self.tr = tr
        self.step, self.read = tr.step, tr.at
        tr.step, tr.at = self.advance, self.sample
        self.neutral = mode == "neutral"
        self.apart = self.neutral or mode.startswith("apart")
        r = json.loads((ROOT / "canal-sections.json").read_bytes())[
            "0" if mode.endswith("0") else "1"
        ]
        self.area = np.array(r["area"])
        self.k = self.area if self.neutral else np.array(r["flow"])
        self.ids = np.array([g.channel_ids.index(j) for j in (228, 229, 230)])
        net = tr.net
        self.inner = net.down[self.ids[:-1]]
        assert np.array_equal(self.inner, net.up[self.ids[1:]])
        for n in self.inner:
            assert np.count_nonzero(net.end_node == n) == 2
            assert n not in net.open_node and not net.is_boundary[n]
            assert all(n not in b.bank_node for b in net.basins)
        self.more = len(net.n) + np.arange(3)
        self.samples = []
        self.worst = 0.0

    def activate(self):
        j = self.ids
        tr = self.tr
        net = tr.net

        def expand(x):
            return np.r_[x, x[j]]

        up, down = expand(net.up), expand(net.down)
        plus = 0
        if self.apart:
            plus = 2
            up[-2:] = down[-3:-1] = net.nodes + np.arange(2)
            tr.cn = np.r_[tr.cn, tr.cn[self.inner]]
        new = replace(
            net,
            nodes=net.nodes + plus,
            up=up,
            down=down,
            length=expand(net.length),
            dispersion=expand(net.dispersion),
        )
        if tr.split is not None:
            tr.split.ports = tuple(
                p if p < len(net.n) else p + 3 for p in tr.split.ports
            )
            assert tuple(new.end_cell[list(tr.split.ports[1:])]) == tr.split.cells
        assert tr.tidal_return is None and not tr.variance
        before = tr.mass()
        old = np.flatnonzero(np.isin(net.channel_of, j))
        tr.c = np.r_[tr.c, tr.c[old]]
        tr.v = np.r_[tr.v, tr.v[old] * self.area[1]]
        tr.v[old] *= self.area[0]
        tr.net = new
        assert abs(before - tr.mass()) < 1.0e-12 * before
        self.active = True

    def advance(self, w):
        if not self.active:
            self.activate()
        j = self.ids
        add = self.more
        v = np.r_[w.volume.astype(float), w.volume[j].astype(float) * self.area[1]]
        v[j] *= self.area[0]
        q = np.pad(w.q_end.astype(float), ((0, 3), (0, 0)))
        # A uniform signed flow offset through the entire corridor leaves
        # each branch's storage change and lateral supply in balance.
        offset = (self.k[1] - self.area[1]) * q[j].mean()
        q[add] = q[j] * self.area[1] + offset
        q[j] -= q[add]
        assert np.max(abs(q[j] + q[add] - w.q_end[j])) < 1.0e-9
        assert np.max(abs(v[j] + v[add] - w.volume[j])) < 1.0e-7

        adjust = {}
        if self.apart:
            for name in ("node_inflow", "node_load", "node_outflow", "boundary_conc"):
                val = getattr(w, name)
                if val is not None:
                    val = np.r_[val.astype(float), val[self.inner].astype(float)]
                    if name != "boundary_conc":
                        val[self.inner] *= self.area[0]
                        val[-2:] *= self.area[1]
                    adjust[name] = val
            for ids, a in ((j, self.area[0]), (add, self.area[1])):
                change = q[ids[:-1], 1] - q[ids[1:], 0]
                initial = w.q_end[j[:-1], 1].astype(float) - w.q_end[j[1:], 0].astype(
                    float
                )
                self.worst = max(self.worst, float(np.max(abs(change - initial * a))))
                assert self.worst < 1.0e-9
        count = self.step(replace(w, q_end=q, volume=v, **adjust))
        if self.apart:
            # Driver expects original drainage-port integrals. Both farm
            # removals are proportional to the corresponding area share.
            t = self.tr.node_concentration_time
            t[self.inner] = self.area[0] * t[self.inner] + self.area[1] * t[-2:]
        return count

    def sample(self, j, x, **kw):
        if self.active and j == self.ids[1]:
            c = np.array([self.read(j, x, **kw), self.read(self.more[1], x, **kw)])
            self.samples.append([*c, self.area @ c])
            return float(c[1])
        return self.read(j, x, **kw)
