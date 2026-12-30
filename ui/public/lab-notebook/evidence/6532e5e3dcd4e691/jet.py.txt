"""Separate vertical-aperture and laboratory observation experiments."""

from dataclasses import replace
from math import sqrt

import numpy as np
from crest import DAM, DEPTH, EPS, LENGTH, SILL, WIDTH, Faces, G, bed, shear, velocity
from measure import LOC, TIMES


def opening(a, b, u, v):
    """Unlimited homogeneous HLL flux on the flat gate face."""
    left, right = sqrt(G * a), sqrt(G * b)
    sl = min(0.0, v - 2 * right if a <= EPS else min(u - left, v - right))
    sr = max(0.0, u + 2 * left if b <= EPS else max(u + left, v + right))
    inv = 1.0 / max(sr - sl, 1e-25)
    mass = (sr * a * u - sl * b * v + sr * sl * (b - a)) * inv
    momentum = (
        sr * a * (u * u + 0.5 * G * a)
        - sl * b * (v * v + 0.5 * G * b)
        + sr * sl * (b * v - a * u)
    ) * inv
    return mass, momentum


def sluice(h, a):
    discharge = a * sqrt(2 * G * h * h / (h + a))
    upstream = discharge**2 / h + 0.5 * G * h * h
    downstream = discharge**2 / a + 0.5 * G * a * a
    return discharge, upstream, downstream


class Jet:
    def __init__(self, z, c, contraction):
        self.c = c
        self.cc = contraction
        self.full = Faces(z, c)
        self.raw = Faces(z, replace(c, lift=0.0, drag=False))
        self.used = 0
        self.free = 0
        self.drowned = 0

    def step(self, h, q, dt, t):
        if self.cc is None or t >= self.c.lift:
            return self.full.step(h, q, dt, t)
        g = self.full.gate
        a, b = h[g - 1 : g + 1]
        opening_height = DEPTH * t / self.c.lift
        if opening_height >= max(a, b) or t <= 0:
            return self.full.step(h, q, dt, t)
        hjet = self.cc * opening_height
        u = q[g - 1] / a if a > EPS else 0.0
        v = q[g] / b if b > EPS else 0.0
        mass, force = opening(a, b, u, v)
        if mass <= 0.0 or b >= hjet or a <= opening_height:
            self.drowned += 1
            return self.full.step(h, q, dt, t)
        j, left, right = sluice(a, hjet)
        updated, momentum, out = self.raw.step(h, q, dt, t)
        if j < mass:
            # Undo the open HLL face on this one flat interface, then apply
            # a common mass flux and side-specific gate pressure reaction.
            self.used += 1
            ratio = dt / self.c.dx
            updated[g - 1] += ratio * (mass - j)
            updated[g] -= ratio * (mass - j)
            momentum[g - 1] += ratio * (force - left)
            momentum[g] -= ratio * (force - right)
            momentum[updated <= EPS] = 0.0
        else:
            self.free += 1
        if self.c.drag:
            momentum = shear(updated, momentum, dt)
        return updated, momentum, out


def optical(samples, t, r, depth):
    """Upper surface from ballistic departures reaching a still-wet receiver."""
    out = depth.copy()
    if r == 0:
        return out
    times, thickness, u = np.asarray(samples).T
    duration = t - times
    runout = duration * u
    ok = (u > sqrt(G * r)) & (duration >= 0.0) & (thickness > EPS)
    for j in np.flatnonzero((LOC > SILL) & (depth > 0.01)):
        delta = LOC[j] - SILL
        miss = runout - delta
        pairs = (miss[:-1] * miss[1:] <= 0) & ok[:-1] & ok[1:]
        floor = bed(LOC[j], r)
        for k in np.flatnonzero(pairs):
            denom = miss[k] - miss[k + 1]
            if abs(denom) < 1e-16:
                continue
            w = miss[k] / denom
            travel = (1 - w) * duration[k] + w * duration[k + 1]
            lower = r - 0.5 * G * travel * travel
            if lower <= floor:
                continue
            thick = (1 - w) * thickness[k] + w * thickness[k + 1]
            out[j] = max(out[j], lower + thick - floor)
    assert np.all(out >= depth) and np.array_equal(out > 0.01, depth > 0.01)
    return out


def run_jet(r, c, cc):
    x = (np.arange(round(LENGTH / c.dx)) + 0.5) * c.dx
    z = bed(x, r)
    faces = Jet(z, c, cc)
    h = np.where(x < DAM, DEPTH, 0.0)
    q = np.zeros_like(h)
    initial = float(h.sum() * c.dx * WIDTH)
    assert abs(initial - DAM * DEPTH * WIDTH) < 1e-10
    elapsed = out = max_loss = minimum = 0.0
    n = 0
    obs = []
    photos = []
    launch = []
    i = round(SILL / c.dx)
    for t in TIMES:
        while t - elapsed > 1e-12:
            speed = float(abs(velocity(h, q)).max())
            wave = sqrt(G * max(float(h.max()), 0.01))
            if speed > 200 or n >= 100000:
                raise ArithmeticError(f"unstable at {elapsed:.8g} s")
            dt = min(c.scale * c.dx * (0.45 / (speed + 2 * wave)), t - elapsed)
            h, q, f = faces.step(h, q, dt, elapsed + 0.5 * dt)
            minimum = min(minimum, float(h.min()))
            if (
                minimum < -EPS
                or f < 0
                or not np.isfinite(h).all()
                or not np.isfinite(q).all()
            ):
                raise ArithmeticError(f"inadmissible at {elapsed:.8g} s")
            np.maximum(h, 0.0, out=h)
            elapsed += dt
            out += f * WIDTH * dt
            n += 1
            max_loss = max(max_loss, abs(initial - h.sum() * c.dx * WIDTH - out))
            if r:
                thickness = max(0.0, 0.5 * (h[i - 1] + h[i] + z[i - 1] + z[i]) - r)
                vel = (q[i - 1] + q[i]) / max(h[i - 1] + h[i], EPS)
                launch.append((elapsed, thickness, vel))
        obs.append(np.maximum(0.0, np.interp(LOC, x, z + h) - bed(LOC, r)))
        photos.append(optical(launch, t, r, obs[-1]))
    if max_loss > 1e-9 or not 0 < out < initial:
        raise ArithmeticError("water balance")
    return (
        np.array(obs),
        np.array(photos),
        {
            "steps": n,
            "initial_m3": initial,
            "out_m3": float(out),
            "min_depth_m": minimum,
            "max_budget_m3": float(max_loss),
            "jet_steps": faces.used,
            "free_steps": faces.free,
            "drowned_or_reverse": faces.drowned,
        },
    )
