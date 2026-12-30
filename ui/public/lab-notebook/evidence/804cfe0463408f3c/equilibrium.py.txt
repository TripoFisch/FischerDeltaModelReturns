"""Independent reduced equations for a single reservoir with fixed common stage."""

from bisect import bisect_right
from decimal import Decimal, localcontext
import math
import json
import hashlib
import fdmr_py
from case216 import HERE, THETA, geometry, sha, pinned

G = 9.81
FLOOR = 1e-3
BOUND = 0.08


def setup():
    pinned()
    assert (
        sha(HERE / "states.json")
        == "15aaa3f25e5d73ced89d0852c0acb42d68df657c8648ab10dc00ee33048455b1"
    )
    geo = geometry()
    r = json.loads((HERE / "states.json").read_bytes())
    assert hashlib.sha256(json.dumps(geo).encode()).hexdigest() == r["geometry_hash"]
    return Pool(*geo), r["runs"]


def openings(d):
    assert len(d) == 8
    return [-sum(d[:3]), -sum(d[3:6]), -sum(d[6:])]


class Pool:
    def __init__(self, levels, areas, devices):
        self.z = levels
        self.a = areas
        self.v = [0.0]
        for i in range(1, len(areas)):
            self.v.append(
                self.v[-1]
                + 0.5 * (areas[i - 1] + areas[i]) * (levels[i] - levels[i - 1])
            )
        self.devices = [d for group in devices for d in group]
        assert len(self.devices) == 8 and all(d[0] == 0 for d in self.devices)

    def area(self, z):
        i = bisect_right(self.z, z) - 1
        if i < 0:
            return self.a[0]
        if i + 1 == len(self.z):
            return self.a[-1]
        return self.a[i] + (z - self.z[i]) / (self.z[i + 1] - self.z[i]) * (
            self.a[i + 1] - self.a[i]
        )

    def volume(self, z):
        i = max(0, bisect_right(self.z, z) - 1)
        return self.v[i] + 0.5 * (self.a[i] + self.area(z)) * (z - self.z[i])

    def delta(self, b, x0, x):
        """Signed storage change without subtracting two full volumes."""
        if x < x0:
            return -self.delta(b, x, x0)
        parts = [x0] + [z - b for z in self.z if x0 < z - b < x] + [x]
        return math.fsum(
            0.5 * (self.area(b + a) + self.area(b + c)) * (c - a)
            for a, c in zip(parts, parts[1:])
        )

    def law(self, x, b):
        """Match Device::law at absolute stage x and fixed boundary b (weirs only)."""
        rows = []
        for d in self.devices:
            _, w, base, height, count, cf, cb, of, ob = d
            forward = x >= b
            high, low = (x, b) if forward else (b, x)
            y = high - base
            a = w * max(0.0, min(height, y))
            c = (
                (cf if forward else cb)
                * count
                * (of if forward else ob)
                * math.sqrt(2.0 * G)
            )
            k = c * a
            if k <= 0:
                rows.append((0.0, 0.0, False))
                continue
            drowned = low > base
            head = high - low if drowned else y
            if forward:
                dh = 2.0 * k * c * (w if y < height else 0.0) * head + k * k
            else:
                dh = k * k if drowned else 0.0
            rows.append(((1.0 if forward else -1.0) * k * k * head, dh, True))
        return rows

    def native(self, z, b):
        raw = [fdmr_py.gate_device_flow(d, z, b) for d in self.devices]
        law = [math.copysign(math.sqrt(abs(qq)), qq) for qq, _, _ in self.law(z, b)]
        assert raw == law
        return raw

    def active(self, b):
        for d in self.devices:
            _, _, base, height, _, cf, cb, of, ob = d
            assert base > b + BOUND or base < b - BOUND and base + height > b + BOUND
            assert cf > 0 and cb > 0 and of > 0 and ob > 0

    def relative_law(self, h, b):
        """At the fixed active set, compute law from the head, not the rounded pool stage."""
        rows = []
        for d in self.devices:
            _, w, base, _, count, cf, cb, of, ob = d
            if b < base:
                rows.append((0.0, 0.0, False))
                continue
            c = (
                (cf if h >= 0 else cb)
                * count
                * (of if h >= 0 else ob)
                * math.sqrt(2.0 * G)
            )
            k = c * w * (b - base + max(h, 0.0))
            slope = k * k + 2 * k * c * w * max(h, 0.0)
            rows.append((k * k * h, slope, True))
        return rows

    def exact(self, b, old, dt):
        """Independent 64-digit stage bisection with decimal piecewise-linear integration."""
        self.active(b)
        with localcontext() as ctx:
            ctx.prec = 64
            Z = Decimal.from_float
            levels = list(map(Z, self.z))
            areas = list(map(Z, self.a))
            boundary = Z(b)
            z0 = Z(old[0])
            theta = Z(THETA)
            q0 = sum(map(Z, old[1:4]))
            t = Z(float(dt))
            gravity = (2 * Z(G)).sqrt()

            def area(z):
                i = bisect_right(levels, z) - 1
                assert 0 <= i < len(levels) - 1
                return areas[i] + (areas[i + 1] - areas[i]) * (z - levels[i]) / (
                    levels[i + 1] - levels[i]
                )

            def delta(z):
                lo, hi = sorted([z0, z])
                knots = [lo] + [x for x in levels if lo < x < hi] + [hi]
                return (1 if z >= z0 else -1) * sum(
                    (c - a) * (area(a) + area(c)) / 2 for a, c in zip(knots, knots[1:])
                )

            def evaluate(z):
                high = max(z, boundary)
                low = min(z, boundary)
                q = []
                for dev in self.devices:
                    _, w, base, height, count, cf, cb, of, ob = map(Z, dev)
                    y = high - base
                    if y <= 0:
                        q.append(Decimal(0))
                        continue
                    k = (
                        (cf * of if z >= boundary else -cb * ob)
                        * count
                        * gravity
                        * w
                        * min(height, y)
                    )
                    q.append(k * (high - max(low, base)).sqrt())
                return delta(z) + t * (theta * sum(q) - (1 - theta) * q0), q

            lo = boundary - Z(BOUND)
            hi = boundary + Z(BOUND)
            assert evaluate(lo)[0] < 0 < evaluate(hi)[0]
            for _ in range(240):
                z = (lo + hi) / 2
                r, q = evaluate(z)
                if r == 0 or z == lo or z == hi:
                    break
                if r > 0:
                    hi = z
                else:
                    lo = z
            assert abs(r) < Decimal("1e-22")
            return float(z - boundary), list(map(float, q)), float(r)
