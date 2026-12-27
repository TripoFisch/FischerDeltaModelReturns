"""Replay-only Railroad Cut hypothesis. This failed the long-range guard."""
from dataclasses import replace

import numpy as np


class TidalBanks:
    """Split wet volume between the moving core and slowly exchanging edges.

    The mobile fraction is estimated from the ratio of low-water to
    mean volume, held fixed after issue. The edges use existing wet
    volume. There is no extra water or external tracer source.
    """

    def __init__(self, grid, tr, volumes, channels, hours):
        js = [grid.channel_ids.index(c) for c in channels]
        net = tr.net
        if not js or len(js) != len(set(js)) or not 0 < hours < np.inf:
            raise ValueError("invalid bank exchange")
        volume = volumes[:, js]
        if not np.isfinite(volume).all() or np.any(volume <= 0):
            raise ValueError("bank exchange requires wet channels")
        self.js = js
        self.hours = hours
        self.cells = np.concatenate([np.arange(net.first[j], net.last[j]+1) for j in js])
        self.sides = tr.c[self.cells].copy()
        self.fractions = np.clip(1-volume.min(axis=0)/volume.mean(axis=0), 0., .5)
        self.share = np.repeat(self.fractions, net.n[js])
        self.limit = np.repeat(volume.min(axis=0)/net.n[js], net.n[js])
        self.offsets = np.cumsum(np.r_[0, net.n[js][:-1]])

    def bank(self, v):
        """The upper half drains between the tidal mean and the previous low."""
        slow = self.share*v
        return (np.minimum(np.maximum(v-self.limit, 0.), slow) + slow)*.5

    def advance(self, tr, w, advance_core):
        """Keep side water through drawdown, fill from the new core, then mix."""
        net, cells, js = tr.net, self.cells, self.js
        v0 = tr.v[cells]
        v1 = np.repeat(np.asarray(w.volume[js], float)/net.n[js], net.n[js])
        if np.any(np.minimum(v0, v1) <= 0) or tr.variance:
            raise ValueError("tidal banks require wet cells and the concentration solver")
        s0, s1 = self.bank(v0), self.bank(v1)
        hold = np.minimum(s0, s1)
        # The forecast always exposes the whole-cell mean. Remove only
        # the mass that will stay on the banks throughout this step.
        tr.c[cells] = (v0*tr.c[cells] - hold*self.sides)/(v0-hold)
        tr.v[cells] = v0-hold
        vol = np.array(w.volume, dtype=float)
        vol[js] = np.add.reduceat(v1-hold, self.offsets)
        count = advance_core(tr, replace(w, volume=vol))
        core = tr.c[cells]
        mean = (core*(v1-hold) + self.sides*hold)/v1
        # Newly inundated bank water comes from the advected core.
        # Relax the contrast analytically at fixed total mass.
        old = np.divide(hold, s1, out=np.zeros_like(s1), where=s1>0)
        edge = core + old*(self.sides-core)
        self.sides = mean + np.exp(-w.dt/(3600*self.hours))*(edge-mean)
        tr.v[cells], tr.c[cells] = v1, mean
        if not np.isfinite(mean).all() or np.any(core < 0) or np.any(self.sides < 0):
            raise ValueError("invalid bank concentration")
        return count
