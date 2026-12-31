"""Positive finite-volume routing using field areas instead of a chosen delay.

The only upstream inputs are samples available at each integration step.
The downstream offset is outside the cells and has its own water account.
"""
from dataclasses import dataclass
import math

import numpy as np

from acquire import SITES

METHODS = ("fit", "manning", "mean", "shelf", "moving")


@dataclass(frozen=True)
class Shape:
    qr: float
    ar: float
    low: float
    high: float
    scale: float

    def __post_init__(self):
        if not (0 < self.low <= 1 and 0 < self.high <= 1 and self.scale > 0
                and self.qr > 0 and self.ar > 0):
            raise ValueError("Nonmonotone or unsupported shape")

    def area(self, q):
        r = q/self.qr
        if r <= 1:
            return self.ar*r**self.low
        return self.ar*(1+self.scale*(r**self.high-1))

    def speed_bound(self, q):
        """Maximum dQ/dA through a given flow, including both sides of the join."""
        r = q/self.qr
        slow = min(1., r)**(1-self.low)/self.low
        fast = r**(1-self.high)/(self.scale*self.high) if r > 1 else 0.
        return self.qr/self.ar*max(slow, fast)


def section(site, method):
    q = site["medianQ"]
    area = site["area"]["robust"]
    width = site["width"]["robust"]["b"]
    a = area["a"]*q**area["b"]
    if method in ("fit", "manning", "mean"):
        b = {"fit": area["b"], "manning": .6, "mean": 1.}[method]
        return Shape(q, a, b, b, 1.)
    if method == "shelf":
        return Shape(q, a, .6, .6+width, .6/(.6+width))
    if method == "moving":
        return Shape(q, a, .6, .6+.4*width, 1.)
    raise ValueError("Unknown routing law")


def parameters(sections, n):
    if n < 2 or n % 2:
        raise ValueError("Two equal-length reaches required")
    return tuple(np.repeat([getattr(s, k) for s in sections], n//2)
                 for k in ("qr", "ar", "low", "high", "scale"))


def flux(area, params):
    """Invert the integrated wetted-area law on each side of the median."""
    qr, ar, low, high, scale = params
    depth = area/ar
    exponent = np.where(depth <= 1, low, high)
    d = np.where(depth <= 1, depth, 1+(depth-1)/scale)
    return qr*d**(1/exponent)


def solve(inflow, dt, sections, length, cells):
    """Use piecewise constant boundary fluxes and store the exact terminal water volume."""
    if not np.isfinite(inflow).all() or min(inflow) < 0 or dt <= 0 or length <= 0:
        raise ValueError("Invalid simulation input")
    dx = length/cells
    params = parameters(sections, cells)
    # For a linear law avoid dividing tiny tails by the reference area and multiplying back.
    linear = params[0]/params[1] if all(s.low == s.high == 1 for s in sections) else None
    current = np.repeat([s.area(inflow[0]) for s in sections], cells//2)
    before = math.fsum(current)*dx
    largest = 0.
    output = np.empty_like(inflow, dtype=float)
    for t, q in enumerate(inflow):
        largest = max(largest, q)
        c = max(s.speed_bound(largest) for s in sections)
        steps = max(1, math.ceil(c*dt/(.8*dx)))
        coeff = dt/(steps*dx)
        total = 0.
        for _ in range(steps):
            outgoing = flux(current, params) if linear is None else current*linear
            total += outgoing[-1]
            current[1:] += coeff*(outgoing[:-1]-outgoing[1:])
            current[0] += coeff*(q-outgoing[0])
        output[t] = total/steps
        if current.min() < 0 or not np.isfinite(current).all():
            raise ArithmeticError("Dry cell or non-finite flow")
    change = math.fsum(current)*dx-before
    residual = math.fsum(inflow-output)*dt-change
    return output, residual, change


def candidates(geometry, cells):
    sites = [geometry["fits"][site] for site in SITES]

    def evaluate(up, u, b, m):
        for method in METHODS:
            sections = tuple(section(x, method) for x in sites)
            q, r, change = solve(up, 3600/m, sections, geometry["length"], cells)
            raw = q[-72*m:]+b-u
            clip = float(np.maximum(0., -raw).sum()*3600/m)
            flags = dict(balanceHours=120, storedChange=change, outletOffsetVolume=(b-u)*72*3600,
                         aboveRange=bool(up.max() > sites[0]["maxQ"] or q.max() > sites[1]["maxQ"]),
                         belowRange=bool(up.min() < sites[0]["minQ"] or q.min() < sites[1]["minQ"]))
            yield method, np.maximum(0., raw), r, clip, flags
    return evaluate
