"""Sample existing water without altering a transport step or a junction."""
from __future__ import annotations

import numpy as np


def shape(x, peclet):
    """Signed exponential on one finite volume, centered on its exact integral."""
    # Reflection gives the reversed-flow profile. Evaluate only non-positive
    # exponential arguments even at a very high cell Peclet number.
    x = np.asarray(x)
    p = np.asarray(peclet)
    positive = p >= 0
    z = np.where(positive, x, 1 - x)
    a = np.maximum(np.abs(p), 1e-6)
    den = -np.expm1(-a)
    ordinate = np.exp(a * (z - 1)) * -np.expm1(-a * z) / den
    mean = 1 / a - np.exp(-a) / den
    y = np.where(positive, ordinate - mean, mean - ordinate)
    return np.where(np.abs(p) < 1e-6, x - .5, y)


def limited(left, cell, right, xi, peclet, exchanged):
    """Clamp the slope, never the point value. Both profiles integrate to cell."""
    dl, dr = cell - left, right - cell
    jump = np.where(dl * dr > 0, np.sign(dl) * np.minimum(abs(dl), abs(dr)), 0.)
    linear = cell + jump * (xi - .5)
    curved = cell + jump * shape(xi, peclet)
    return linear, linear + (curved - linear) * -np.expm1(-exchanged)


class Locations:
    """Fixed channel identities and locations. Use equal volumes inside each reach."""

    def __init__(self, net, channels, station_m):
        self.channel = j = np.asarray(channels)
        self.fraction = z = np.asarray(station_m) / net.length[j]
        if not np.all((z >= 0) & (z <= 1)):
            raise ValueError("out of channel")
        n = net.n[j]
        relative = z * n
        k = np.minimum(relative.astype(int), n - 1)
        self.xi = relative - k
        self.i = i = net.first[j] + k
        self.left_end, self.right_end = k == 0, k == n - 1
        self.left = np.maximum(i - 1, net.first[j])
        self.right = np.minimum(i + 1, net.last[j])
        self.up, self.down = net.up[j], net.down[j]
        self.ratio = np.divide(net.dx[i], net.dispersion[j], out=np.zeros_like(z),
                               where=net.dispersion[j] > 0)

    def read(self, block, flows, seconds):
        """Read at the last record of a reporting interval. No future flow is used."""
        c = block.c[self.i]
        left, right = block.c[self.left], block.c[self.right]
        # An incoming node can constrain an end slope only during unambiguous
        # inflow. The outgoing end or a reversal gets a zero-limited slope.
        qu, qd = flows[:, self.channel, 0], flows[:, self.channel, 1]
        left = np.where(self.left_end & np.all(qu > 0, axis=0), block.cn[self.up], left)
        right = np.where(self.right_end & np.all(qd < 0, axis=0), block.cn[self.down], right)
        q = np.mean(qu + (qd - qu) * self.fraction, axis=0)
        exchanged = abs(q) * seconds / block.v[self.i]
        # In this model diffusivity = dispersion length times speed.
        peclet = np.sign(q) * self.ratio
        linear, directional = limited(left, c, right, self.xi, peclet, exchanged)
        if not np.all((directional >= np.minimum(left, right) - abs(right - left) * 1e-12)
                      | (directional == c)):
            raise ArithmeticError("undershoot")
        if not np.all((directional <= np.maximum(left, right) + abs(right - left) * 1e-12)
                      | (directional == c)):
            raise ArithmeticError("overshoot")
        return c, linear, directional, q
