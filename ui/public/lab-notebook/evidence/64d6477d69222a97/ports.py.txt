"""Observe the existing solver's advective face concentrations and water."""
import numpy as np


class Flux:
    """Read-only observer. Delegate to the original split after recording its inputs."""

    def __init__(self, grid, tr, groups):
        self.grid = grid
        self.groups = groups
        self.split = tr.split
        self.net = net = tr.net
        indices = [grid.channel_ids.index(i) for ids in groups.values() for i in ids]
        self.indices = np.array(indices)
        self.ends = np.array([k for j in indices for k in (j, j+len(net.n))])
        self.nodes = net.end_node[self.ends]
        self.cells = [np.flatnonzero(np.isin(net.channel_of,
                      [grid.channel_ids.index(c) for c in cs])) for cs in groups.values()]
        # Neither special junction can alter a monitored channel after sampling.
        if tr.split is not None:
            assert not set(tr.split.ports[1:]).intersection(self.ends)
        if tr.tidal_return is not None:
            assert tr.tidal_return.branch not in self.ends and tr.tidal_return.approach not in self.ends
        self.donors = np.array([k for k, j in enumerate(net.end_node)
                                if str(grid.node_ids[j]) in ("72", "97")], dtype=int)
        self.receiver = np.equal.outer(net.end_node[self.donors], self.nodes)
        self.flow = np.zeros((len(self.ends), 4))
        self.sources = np.zeros((len(self.donors), 2))
        self.elapsed = 0.
        self.samples = []
        self.cycles = []
        self.sample(tr)
        tr.split = self

    def route(self, rate, flow, total, face, mixed, dt):
        q = flow[self.ends]
        into = np.maximum(-q, 0.) * dt
        out = np.maximum(q, 0.) * dt
        self.flow[:, 0] += into
        self.flow[:, 1] += out
        self.flow[:, 2] += into * mixed[self.nodes]
        self.flow[:, 3] += out * face[self.ends]
        if len(self.indices) > 2:
            # Incoming donors contribute in proportion to their share of supply.
            den = total[self.net.end_node[self.donors]]
            used = self.receiver @ into
            passed = np.divide(used * np.maximum(flow[self.donors], 0.), den,
                               out=np.zeros_like(used), where=den > 1.e-9)
            self.sources[:, 0] += passed
            self.sources[:, 1] += passed * face[self.donors]
        self.elapsed += dt
        if self.split is not None:
            self.split.route(rate, flow, total, face, mixed, dt)

    def sample(self, tr):
        self.samples.append([[float(tr.v[c].sum()), float(tr.v[c] @ tr.c[c])]
                             for c in self.cells])

    def finish_cycle(self, tr, seconds):
        assert abs(self.elapsed - seconds) < 1.e-4
        self.sample(tr)
        self.cycles.append((seconds, self.flow.copy(), self.sources.copy()))
        self.flow.fill(0.)
        self.sources.fill(0.)
        self.elapsed = 0.

    def arrays(self):
        def label(ports):
            return np.array([[int(self.grid.channel_ids[i % len(self.net.n)]),
                              int(self.grid.node_ids[self.net.end_node[i]])] for i in ports])
        span, flux, supply = zip(*self.cycles)
        return dict(inventory=np.array(self.samples), seconds=np.array(span),
                    flux=np.array(flux), ports=label(self.ends),
                    donors=label(self.donors), supply=np.array(supply))

