"""Conservative storage of ebb water that can re-enter on a reversing tide."""
from dataclasses import replace

import numpy as np


class TidalReturn:
    """Keep a portion of the approach's existing water near a branch mouth.

    Between steps the transport state always contains full volumes and
    concentrations. Only the stored concentration needs separate memory.
    """

    def __init__(self, grid, tr, volumes, branch, approach, hours):
        net = tr.net
        b, a = map(grid.channel_ids.index, (branch, approach))
        if b == a or not 0 < hours < np.inf or tr.variance:
            raise ValueError("invalid tidal return configuration")
        ends = [{net.up[j]: j, net.down[j]: j + len(net.n)} for j in (b, a)]
        common = ends[0].keys() & ends[1].keys()
        if len(common) != 1 or any(len(e) != 2 for e in ends):
            raise ValueError("tidal return requires one unambiguous junction")
        self.node = common.pop()
        if net.is_boundary[self.node]:
            raise ValueError("tidal return requires an interior junction")
        self.branch, self.approach = (e[self.node] for e in ends)
        self.receivers = net.end_cell
        self.host = a
        self.cells = slice(net.first[a], net.last[a] + 1)
        self.n = net.n[a]
        self.hours = hours
        wet = volumes[:, [a, b]]
        if not wet.size or not np.isfinite(wet).all() or np.any(wet <= 0):
            raise ValueError("tidal return requires wet channels")
        # Estimate the exchange volume from the tide before issue. Leave
        # at least half the preceding low-water volume in the moving core.
        v = volumes[:, b]
        self.store = min(.5 * float(volumes[:, a].min()), float(v.mean()) - float(v.min()))
        self.edge = tr.c[self.cells].copy()

    def route(self, rate, flow, total, face, dt):
        """Exchange just the donor's share of the receiver's draw at each substep."""
        q, a = flow[self.branch], flow[self.approach]
        supply = total[self.node]
        if supply <= 1e-8 or q*a >= 0 or self.store <= 0:
            return
        donor, receiver = self.branch, self.approach
        if q < 0:
            donor, receiver = receiver, donor
        amount = -q*a/supply*dt
        change = (face[donor] - self.edge) * (-np.expm1(-amount/self.store))
        self.edge += change
        # The normal mixed flux already includes the donor's entire load.
        # Deduct exactly what stayed behind (or add what came back).
        rate[self.receivers[receiver]] -= change.mean()*self.store/dt

    def advance(self, tr, water):
        """Advance the moving core, restore the full mean and relax the contrast."""
        cells = self.cells
        wet = tr.v[cells]
        keep = self.store/self.n
        end = water.volume[self.host]/self.n
        if not (np.all(wet > keep) and end > keep):
            raise ValueError("tidal return exceeds available water")
        tr.c[cells] = (wet*tr.c[cells] - keep*self.edge)/(wet-keep)
        tr.v[cells] -= keep
        volume = np.array(water.volume, dtype=float)
        volume[self.host] -= self.store
        count = tr._advance(replace(water, volume=volume))
        core = tr.c[cells]
        if not np.isfinite(core).all() or np.any(core < 0):
            raise ValueError("invalid tidal return concentration")
        mean = (core*(end-keep) + self.edge*keep)/end
        self.edge = mean + (self.edge-mean)*np.exp(-water.dt/(3600*self.hours))
        tr.v[cells] = end
        tr.c[cells] = mean
        return count
