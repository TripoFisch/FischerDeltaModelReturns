"""Conservative routing of an incompletely mixed tributary at a split."""


class JunctionSplit:
    """Prefer one outlet for the tributary plume while both outlets draw.

    Ports are resolved from connectivity, so a channel's digitisation
    direction does not prescribe which way water actually flows.
    """

    def __init__(self, grid, tributary, preferred, other):
        net = grid.net
        ids = (tributary, preferred, other)
        if len(set(ids)) != 3:
            raise ValueError("a split requires three distinct channels")
        n = len(net.n)
        ends = []
        for channel in ids:
            j = grid.channel_ids.index(channel)
            if net.up[j] == net.down[j]:
                raise ValueError("ambiguous loop at split")
            ends.append({net.up[j]: j, net.down[j]: j+n})
        common = set(ends[0]).intersection(*ends[1:])
        if len(common) != 1 or net.is_boundary[next(iter(common))]:
            raise ValueError("split must share one interior junction")
        self.node = common.pop()
        self.ports = tuple(e[self.node] for e in ends)
        self.cells = tuple(net.end_cell[i] for i in self.ports[1:])
        self.seconds = 0.
        self.shifted = 0.

    def route(self, rate, inflow, total, face, mixed, dt):
        """Swap equal volumes between outlets without changing any discharge."""
        i, j, k = self.ports
        q, preferred, other = inflow[i], -inflow[j], -inflow[k]
        rest = total[self.node] - q
        if min(q, preferred, other, rest) <= 1e-8:
            return
        # Each outlet starts with a tributary fraction q / total. Exchange
        # its complement at the preferred outlet for the tributary share
        # at the other outlet, stopping when either supply is exhausted.
        # Expressing this in terms of the mixture avoids subtracting loads
        # to reconstruct the remaining stream's concentration.
        excess = face[i] - mixed[self.node]
        amount = min(preferred, other * q / rest) * excess
        a, b = self.cells
        rate[a] += amount
        rate[b] -= amount
        self.seconds += dt
        self.shifted += dt * amount
