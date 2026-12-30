"""Volume-conservative recession coordinates on a rectangular floodplain raster."""

import numpy as np


def perimeters(bed, dx, dy, levels):
    """Add an exposed edge when its lower side floods and remove it when both do."""
    z = np.pad(bed, 1, constant_values=np.inf)
    result = np.zeros(len(levels))
    for lhs, rhs, span in [(z[1:], z[:-1], dx), (z[:, 1:], z[:, :-1], dy)]:
        use = lhs != rhs
        low = np.minimum(lhs[use], rhs[use])
        high = np.maximum(lhs[use], rhs[use])
        high = high[np.isfinite(high)]
        rise = levels.searchsorted(low)
        fall = levels.searchsorted(high)
        assert np.array_equal(levels[rise], low) and np.array_equal(levels[fall], high)
        delta = np.bincount(rise, minlength=len(levels)) - np.bincount(
            fall, minlength=len(levels)
        )
        result += span * delta.cumsum()
    assert np.all(result > 0)
    return result


def direct(bed, h, dx, dy):
    wet = np.pad(bed < h, 1)
    return float(
        dx * np.count_nonzero(wet[1:] != wet[:-1])
        + dy * np.count_nonzero(wet[:, 1:] != wet[:, :-1])
    )


class Front:
    """Coordinate integral dV / driving_extent, with exact terrain breakpoints."""

    def __init__(self, fine, dx, dy, large, cell):
        levels, counts = np.unique(fine[np.isfinite(fine)], return_counts=True)
        assert len(levels) > 1
        area = dx * dy * counts.cumsum()
        fine_length = perimeters(fine, dx, dy, levels)
        large_length = perimeters(large, cell, cell, levels)
        # Coarse contact means at least one wet subcell, including small puddles.
        assert np.nanmin(fine) == np.nanmin(large)
        self.levels = levels
        self.drives = {
            "volume": np.ones_like(levels),
            "stage": area,
            "shore": fine_length,
            "coarse": large_length,
            "compact": 2 * np.sqrt(np.pi * area),
        }
        self.coordinate = {}
        for name, drive in self.drives.items():
            increments = np.diff(levels) * area[:-1] / drive[:-1]
            c = np.r_[0.0, increments.cumsum()]
            assert np.all(np.diff(c) > 0)
            self.coordinate[name] = c
        self.minimum = levels[0]
        self.checks = []
        for h in np.linspace(levels[0], levels[-1], 17)[1:]:
            j = int(np.searchsorted(levels, h)) - 1
            for drive, z, x, y in (
                ("shore", fine, dx, dy),
                ("coarse", large, cell, cell),
            ):
                measured = direct(z, h, x, y)
                assert abs(measured - self.drives[drive][j]) < 1e-6
            v = float(np.maximum(0.0, h - fine).sum() * dx * dy)
            error = abs(v - self.at("volume", h))
            assert error < 1e-5 + v * 1e-10
            for name in self.drives:
                assert abs(self.from_coord(name, self.at(name, h)) - h) < 1e-8
            self.checks.append(
                {
                    "level_m": float(h),
                    "fine_m": float(fine_length[j]),
                    "coarse_m": float(large_length[j]),
                    "volume_error_m3": error,
                }
            )

    def at(self, name, h):
        assert self.minimum <= h <= self.levels[-1]
        return float(np.interp(h, self.levels, self.coordinate[name]))

    def from_coord(self, name, c):
        assert c <= self.coordinate[name][-1] + 1e-8
        return float(np.interp(max(0.0, c), self.coordinate[name], self.levels))

    def estimate(self, name, h0, h1, seconds):
        assert seconds > 0
        return (self.at(name, h0) - self.at(name, h1)) / seconds

    def advance(self, name, h1, rate, elapsed):
        c = self.at(name, h1)
        requested = max(0.0, rate) * elapsed
        h = self.from_coord(name, c - requested)
        assert self.minimum <= h <= h1 + 1e-9
        assert abs(self.at(name, h) - max(0.0, c - requested)) < 1e-6
        return h, requested >= c


def check():
    rng = np.random.default_rng(11)
    count = 0
    for _ in range(24):
        z = rng.integers(-4, 5, (13, 16)).astype(float)
        z[rng.random(z.shape) < 0.2] = np.inf
        levels = np.unique(z[np.isfinite(z)])
        edges = perimeters(z, 2.0, 3.0, levels)
        for h, length in zip(levels, edges, strict=True):
            assert direct(z, h + 0.01, 2.0, 3.0) == length
            count += 1
    x = np.array([[0.0, 0.0, 1.0], [0.0, 2.0, np.inf], [3.0, 4.0, 4.0]])
    model = Front(x, 1.0, 1.0, x, 1.0)
    for name in model.drives:
        assert model.advance(name, 1.0, 1e6, 1.0) == (0.0, True)
        assert model.advance(name, 1.0, -1.0, 1.0) == (1.0, False)
        assert (
            abs(
                model.advance(name, 2.0, model.estimate(name, 2.0, 1.0, 17.0), 17.0)[0]
                - 1.0
            )
            < 1e-10
        )
    return count


if __name__ == "__main__":
    print(check())
