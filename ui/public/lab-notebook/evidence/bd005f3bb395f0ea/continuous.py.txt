"""An offline trajectory for the same restricted, submerged one-opening controls."""

import math
from numpy.polynomial.legendre import leggauss
from local_event import Uniform, unsupported
from trajectories import inflow
from equilibrium import G

# Eight-point quadrature of elapsed time and independently accumulated volume.
QUAD = tuple((float(x), float(w)) for x, w in zip(*leggauss(8), strict=True))


def integrate(p, support, h, q0, dt):
    reason = unsupported(p, support, h, q0, dt)
    if reason:
        return dict(status="unsupported", reason=reason)
    pool = Uniform(p)
    x0 = math.sqrt(abs(h))
    sgn = -1.0 if h < 0.0 else 1.0
    if not p.orifice:
        _, w, base, _, count, cf, cb, of, ob = p.device
        c = w * count * math.sqrt(2.0 * G) * (cf * of if sgn > 0.0 else cb * ob)

    def interval(x):
        # Time from x0 down to x, with x = sqrt(abs(head)). Discharge is
        # x times a finite, positive factor even as the heads approach zero.
        if x == x0:
            return 0.0, 0.0
        terms = []
        volume = []
        radius = 0.5 * (x0 - x)
        for node, wgt in QUAD:
            y = x + (node + 1.0) * radius
            k = (
                p.orifice * math.sqrt(2.0 * G)
                if p.orifice
                else c * (p.boundary - base + max(0.0, sgn * y * y))
            )
            duration = wgt * radius * 2.0 * p.area / k
            terms.append(duration)
            volume.append(-sgn * k * y * duration)
        return math.fsum(terms), math.fsum(volume)

    arrival, water = interval(0.0)
    if dt >= arrival or arrival - dt <= 16.0 * math.ulp(arrival):
        end = 0.0
        q = 0.0
        elapsed = arrival
    else:
        a = 0.0
        b = x0
        for _ in range(110):
            x = (a + b) / 2.0
            if x == a or x == b:
                break
            t, _ = interval(x)
            if t < dt:
                b = x
            else:
                a = x
        x = min([a, b], key=lambda u: abs(interval(u)[0] - dt))
        elapsed, water = interval(x)
        end = sgn * x * x
        q = inflow(pool, p.boundary, end)
    assert abs(elapsed - min(dt, arrival)) < 1.0e-7
    assert abs(water - p.area * (end - h)) < 1.0e-6
    assert h * end >= 0.0 and abs(end) <= abs(h) + 1.0e-15
    return dict(
        status="valid", head=end, inflow=q, net=water, arrival=arrival, elapsed=elapsed
    )
