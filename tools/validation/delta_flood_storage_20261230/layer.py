"""Two stores over the same bed footprint. Neither consumes an observed pump series."""

import math

import numpy as np


class Layer:
    """Tabulate volume and mobile drainable water at exact terrain breakpoints."""

    def __init__(self, elevations, area, depth):
        assert area > 0 and depth > 0 and np.all(np.isfinite(elevations))
        z, counts = np.unique(elevations, return_counts=True)
        assert len(z) > 1
        grid = np.union1d(z, z - depth)
        grid = grid[grid >= z[0]]
        v = np.r_[0.0, (np.diff(z) * area * counts.cumsum()[:-1]).cumsum()]

        def volume(h):
            return np.interp(h, z, v) + np.maximum(h - z[-1], 0.0) * (
                area * len(elevations)
            )

        self.h = grid
        self.surface = volume(grid)
        # Clamp each column to [0, depth]. Subtract water already present
        # below the lowest surface elevation. It cannot drain in this study.
        pores = volume(grid + depth) - self.surface
        self.unit = pores - pores[0]
        self.base = float(pores[0])
        self.depth = depth
        assert np.all(np.diff(self.surface) > 0)
        assert np.all(np.diff(self.unit) >= -1e-6)

    def components(self, h):
        assert self.h[0] <= h <= self.h[-1]
        return float(np.interp(h, self.h, self.surface)), float(
            np.interp(h, self.h, self.unit)
        )

    def soil(self, surface):
        return float(np.interp(surface, self.surface, self.unit))

    def verify(self, heights, area):
        # Independent column sum including the immobile reference.
        differences = []
        for h in np.linspace(self.h[0], self.h[-1], 17):
            v, p = self.components(h)
            direct = np.maximum(h - heights, 0.0).sum() * area
            trapped = np.clip(h + self.depth - heights, 0.0, self.depth).sum() * area
            differences.extend([abs(direct - v), abs(trapped - self.base - p)])
        assert max(differences) < 1e-4
        return max(differences)

    def train(self, h0, h1, seconds, tau, step):
        """Return earlier surface loss and the initial/final unit soil stores."""
        v0, p0 = self.components(h0)
        v1, p1 = self.components(h1)
        if tau:
            n = math.ceil(seconds / step)
            alpha = -math.expm1(-seconds / (n * tau))
            # Midpoint target over each interval between earlier measurements.
            p1 = p0
            for i in range(n):
                h = h0 + (h1 - h0) * ((i + 0.5) / n)
                p1 += (float(np.interp(h, self.h, self.unit)) - p1) * alpha
        return v0, v1, p0, p1

    def draw(self, v, p, fraction, tau, rate, seconds, step):
        """Finite withdrawal from the combined supply, capped once only."""
        total = v + p
        demand = max(0.0, rate) * seconds
        capped = 0
        if not tau:
            target = max(0.0, total - demand)
            h = float(np.interp(target, self.surface + fraction * self.unit, self.h))
            v, unit = self.components(h)
            p = fraction * unit
            removed = min(demand, total)
        else:
            removed = 0.0
            n = math.ceil(seconds / step)
            alpha = -math.expm1(-seconds / (n * tau))
            for _ in range(n):
                potential = alpha * max(0.0, p - fraction * self.soil(v))
                # One-way lag on a receding bank. Pause extra return if the
                # intake cannot keep up. Do not force a rewetting cycle.
                returned = min(demand / n, potential)
                capped += int(returned < potential)
                take = min(v + returned, demand / n)
                p -= returned
                v += returned - take
                v = max(0.0, v)
                removed += take
            h = float(np.interp(v, self.surface, self.h))
        residual = abs(total - removed - v - p)
        assert (
            residual < 1e-4 and p >= -1e-6 and v >= 0 and 0 <= removed <= demand + 1e-4
        )
        return {
            "surface_m3": v,
            "soil_m3": p,
            "removed_m3": removed,
            "unfilled_m3": max(0.0, demand - removed),
            "balance_error_m3": residual,
            "return_limited_steps": capped,
            "head_m": h,
        }


def tests():
    n = 0
    bed = np.array([0.0, 0.0, 2.0, 3.0])
    layer = Layer(bed, 1.0, 1.0)
    layer.verify(bed, 1.0)
    assert layer.components(1.5) == (3.0, 0.5)
    for tau in (0, 1, 100):
        for fraction in (0, 0.2, 0.5):
            start = layer.draw(3.0, 0.5 * fraction, fraction, tau, 0, 100, 1)
            assert start["removed_m3"] == 0 and start["head_m"] == 1.5
            dry = layer.draw(3.0, 0.5 * fraction, fraction, tau, 100, 100, 1)
            assert dry["surface_m3"] == 0 and dry["unfilled_m3"] > 0
            if tau and fraction:
                assert 0 < dry["soil_m3"] < fraction * 0.5
            n += 1
    # One linear layer, 2 m² at the surface and 0.5 m² effective pore area.
    known = layer.draw(3.0, 0.25, 0.5, 0, 0.125, 8, 1)
    assert abs(known["head_m"] - 1.1) < 1e-10
    return n


if __name__ == "__main__":
    print(tests())
