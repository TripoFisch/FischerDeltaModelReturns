import numpy as np
from dataclasses import replace


class CutExchange:
    """Tidal cut with a slowly exchanging fringe and a preferred exit bank.

    The stored fraction is part of the existing wet volume. Drawdown
    releases it before a pass, filling takes it from the core after the
    pass. The two concentrations relax toward the conserved volume mean.
    """
    def __init__(self, grid, tr, fraction, hours, steer):
        if not (0 <= fraction < 1 and hours > 0 and 0 <= steer <= 1):
            raise ValueError("invalid cut exchange")
        self.fraction, self.seconds, self.steer = fraction, hours * 3600, steer
        net = tr.net
        self.cut = [grid.channel_ids.index(c) for c in (258, 259)]
        self.cells = np.concatenate([np.arange(net.first[j], net.last[j]+1) for j in self.cut])
        i = self.cut[0]
        j = grid.channel_ids.index(144)
        k = grid.channel_ids.index(145)
        if net.up[i] != net.up[j] or net.up[i] != net.down[k] or net.down[i] != net.up[self.cut[1]]:
            raise ValueError("changed orientation at the cut")
        self.ports = i, j, k + len(net.n)
        self.outlets = net.first[j], net.last[k]
        self.node = net.up[i]
        self.side = tr.c[self.cells].copy()
        self.shifted = 0.

    def route(self, rate, inflow, total, face, mixed, dt):
        """Preserve water and the sum of outward loads at the split."""
        i, j, k = self.ports
        q, west, east = inflow[i], -inflow[j], -inflow[k]
        all_in = total[self.node]
        if min(q, west, east, all_in - q) <= 1e-8 or not self.steer:
            return
        # The rest of the inflow contains the other streams and externals.
        # Exchange equal volumes of the cut water and that remainder
        # between two outflows. No other port changes its mixture.
        excess = face[i] - mixed[self.node]
        amount = min(west, east * q / (all_in - q)) * self.steer * excess
        left, right = self.outlets
        rate[left] += amount
        rate[right] -= amount
        self.shifted += dt * amount

    def advance(self, tr, w, step):
        if not self.fraction:
            return step(tr, w)
        net, cells, cut = tr.net, self.cells, self.cut
        v0 = tr.v[cells]
        v1 = np.repeat(np.asarray(w.volume[cut], float) / net.n[cut], net.n[cut])
        if np.any(np.minimum(v0, v1) <= 0):
            raise ValueError("cut must stay wet")
        storage = self.fraction * np.minimum(v0, v1)
        tr.c[cells] = (v0 * tr.c[cells] - storage * self.side) / (v0 - storage)
        tr.v[cells] = v0 - storage
        vol = np.asarray(w.volume, float).copy()
        vol[cut] = np.add.reduceat(v1 - storage, np.cumsum(np.r_[0, net.n[cut][:-1]]))
        count = step(tr, replace(w, volume=vol))
        core = tr.c[cells]
        mean = (core * (v1 - storage) + self.side * storage) / v1
        edge = core + storage / (self.fraction * v1) * (self.side - core)
        self.side = mean + np.exp(-w.dt/self.seconds) * (edge - mean)
        tr.v[cells], tr.c[cells] = v1, mean
        if np.any(core <= 0) or np.any(self.side <= 0):
            raise ValueError("nonpositive concentration in the cut")
        return count
