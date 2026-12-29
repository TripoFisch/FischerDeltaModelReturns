"""Conserve the parent water and tracer while returning local donor values."""

import numpy as np

from ledger import Ledger


def advance(c, f, va, vb, water_in, water_out, loads, recirculate=0):
    """Inputs are amounts over one substep, not rates. Positive transfer points east."""
    net = water_in - water_out
    transfer = net[0] - f[0] * net.sum()
    loop = recirculate * abs(transfer)
    east = max(transfer, 0) + loop
    west = max(-transfer, 0) + loop
    outgoing = water_out + np.array([east, west])
    fraction = (outgoing / (f * va)).max()
    assert fraction <= 1
    mass = c * (f * va - outgoing) + loads + np.array([west * c[1], east * c[0]])
    return mass / (f * vb), transfer, loop, fraction


class Partition(Ledger):
    def __init__(self, tr, g, arm):
        super().__init__(tr, g)
        assert arm in ("neutral", "separate", "lower", "loop")
        west = self.geom["west_share_0" if arm == "lower" else "west_share_1"]
        self.f = np.array([west, 1 - west])
        self.c = np.full(2, self.start)
        self.arm = arm
        self.trace = []
        self.minimum = self.start
        self.error = self.cfl = 0.0

    def supply(self, donor, cp):
        super().supply(donor, cp)
        donor[self.ports] = self.c[self.east]

    def advance(self, h, k, s, of, cn, donor, p_in, p_load, p_out, a, b, m):
        super().advance(h, k, s, of, cn, donor, p_in, p_load, p_out, a, b, m)
        p = self.pool
        # No distribution for lateral abstractions is established here.
        assert p_in[p] == p_load[p] == p_out[p] == 0
        q = of[self.ports] * h
        plus = np.maximum(q, 0)

        def side(v):
            return np.bincount(self.east, v, minlength=2)

        vi, vo, mi = side(plus), side(np.maximum(-q, 0)), side(plus * cn[self.nodes])
        c, net, loop, cfl = advance(
            self.c, self.f, a[p], b[p], vi, vo, mi, int(self.arm == "loop")
        )
        err = abs(c @ self.f * b[p] - m[p]) / max(1, abs(m[p]))
        assert err < 1e-9 and np.isfinite(c).all() and c.min() >= 0
        self.minimum = min(self.minimum, c.min())
        self.error = max(self.error, err)
        self.cfl = max(self.cfl, cfl)
        if k == 0:
            self.total = self.returned = 0.0
        self.total += net
        self.returned += loop
        if self.arm == "neutral":
            c[:] = m[p] / b[p]
        self.c = c
        if k + 1 == s:
            self.trace.append([*c, self.total, self.returned])

    def summary(self):
        return {
            "min_sector": float(self.minimum),
            "max_draw": float(self.cfl),
            "max_partition_residual": float(self.error),
            "west_volume_fraction": float(self.f[0]),
        }
