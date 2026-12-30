"""Physical zero-inertia limit for a common fixed boundary in the submerged range."""

from bisect import bisect_right
from math import atan, fsum, sqrt
from equilibrium import BOUND, G


def interval(a, b):
    """Composite Simpson weights on one smooth interval."""
    n = 64
    dx = (b - a) / n
    for j in range(n + 1):
        factor = 1 if j in (0, n) else (4 if j % 2 else 2)
        yield a + j * dx, dx * factor / 3.0


class Relaxation:
    """Integrate dV/dt = -sum(d) exactly on a segment of fixed gate status."""

    def __init__(self, pool, b, h0):
        pool.active(b)
        assert abs(h0) < BOUND
        self.pool = pool
        self.b = b
        self.h = h0
        self.x = sqrt(abs(h0))
        self.sign = 1 if h0 >= 0 else -1
        self.c = 0.0
        self.d = 0.0
        for _, width, base, _, count, cf, cb, of, ob in pool.devices:
            if base > b:
                continue
            f = width * count * sqrt(2.0 * G) * (cf * of if h0 >= 0 else cb * ob)
            self.c += f * (b - base)
            if h0 >= 0:
                self.d += f
        assert self.c > 0 and self.d >= 0

    def segments(self, x1):
        """Split where a tabulated storage level changes the local area slope."""
        assert 0.0 <= x1 <= self.x
        split = [x1, self.x]
        for z in self.pool.z:
            u = self.sign * (z - self.b)
            if u > 0 and x1 < sqrt(u) < self.x:
                split.append(sqrt(u))
        split.sort()
        return zip(split, split[1:])

    def travel(self, x1):
        """Exact time from the initial root-head magnitude to x1."""
        total = []
        for l, r in self.segments(x1):
            z = self.b + self.sign * (0.5 * (l + r)) ** 2
            p = self.pool
            i = bisect_right(p.z, z) - 1
            assert 0 <= i < len(p.z) - 1
            slope = (p.a[i + 1] - p.a[i]) / (p.z[i + 1] - p.z[i])
            # A = a + b*x² and sum |flow| = x (c + d*x²).
            a = p.a[i] + slope * (self.b - p.z[i])
            b = self.sign * slope
            c = self.c
            d = self.d
            if d > 0:
                angle = atan(sqrt(d / c) * (r - l) / (1.0 + (d / c) * l * r))
                sec = 2 * ((b / d) * (r - l) + (a - b * c / d) * angle / sqrt(c * d))
            else:
                sec = 2 * (r - l) * (a + b * (r * r + r * l + l * l) / 3.0) / c
            assert sec >= 0.0
            total.append(sec)
        return fsum(total)

    def check_integral(self, x1):
        """Independent numerical quadrature through the original device-law implementation."""
        terms = []
        water = []
        for l, r in self.segments(x1):
            for x, weight in interval(l, r):
                z = self.b + self.sign * x * x
                # Divide the active laws by x using the finite limiting value at zero.
                k = 0.0
                for row in self.pool.devices:
                    shape, width, base, height, count, cf, cb, of, ob = row
                    assert shape == 0
                    y = max(z, self.b) - base
                    a = width * max(0.0, min(y, height))
                    k += (
                        count
                        * (cf * of if self.sign > 0 else cb * ob)
                        * sqrt(2.0 * G)
                        * a
                    )
                seconds = weight * 2.0 * self.pool.area(z) / k
                terms.append(seconds)
                water.append(-self.sign * k * x * seconds)
        return fsum(terms), fsum(water)

    def state(self, dt):
        assert dt > 0.0
        stop = self.travel(0.0)
        check_stop, _ = self.check_integral(0.0)
        assert abs(stop - check_stop) < max(1.0e-7, 1.0e-9 * stop)
        if dt >= stop:
            x = 0.0
        else:
            a = 0.0
            c = self.x
            for _ in range(100):
                x = 0.5 * (a + c)
                if x == a or x == c:
                    break
                if self.travel(x) > dt:
                    a = x
                else:
                    c = x
            x = min([a, c], key=lambda y: abs(self.travel(y) - dt))
        elapsed, water = self.check_integral(x)
        assert abs(elapsed - min(stop, dt)) < max(1.0e-7, 1.0e-9 * min(stop, dt))
        end = self.sign * x * x
        q = -self.sign * x * (self.c + self.d * x * x)
        dv = self.pool.delta(self.b, self.h, end)
        assert abs(water - dv) < 1.0e-6
        assert self.h * end >= 0 and abs(end) <= abs(self.h) + 1.0e-17
        assert dt < stop or (end == 0.0 and q == 0.0)
        return dict(
            settling_seconds=stop,
            moving_seconds=elapsed,
            head=end,
            inflow=q,
            volume=dv,
            mean_inflow=dv / dt,
            water_mismatch=water - dv,
            initial_flow=-self.sign * self.x * (self.c + self.d * self.x**2),
            settling_error=check_stop - stop,
            elapsed_error=elapsed - min(stop, dt),
            segments=len(list(self.segments(0.0))),
        )
