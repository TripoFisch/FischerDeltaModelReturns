"""One-dimensional wetting and drying experiment. No native coupling."""

from dataclasses import dataclass
from math import sqrt

import numpy as np
from flume import DAM, DEPTH, LENGTH, SILL, WIDTH, G, bed, velocity
from measure import LOC, TIMES

NU = 1e-6
EPS = 1e-10


@dataclass(frozen=True)
class Config:
    lift: float = 0.0
    drag: bool = False
    head: bool = False
    dx: float = 0.01
    scale: float = 1.0
    mean_bed: bool = False


def integrated_bed(x, dx, r):
    """Average semicircle height using an exact antiderivative."""
    if r == 0:
        return np.zeros_like(x)

    def area(offset):
        s = np.clip(offset - SILL, -r, r)
        return 0.5 * (
            s * np.sqrt(np.maximum(0.0, r * r - s * s)) + r * r * np.arcsin(s / r)
        )

    z = (area(x + 0.5 * dx) - area(x - 0.5 * dx)) / dx
    assert abs(dx * sum(z) - np.pi * r * r / 2) < 1e-9 and z.min() >= -1e-10
    return np.maximum(0.0, z)


def shear(h, q, dt):
    # Darcy-Weisbach using all three wetted sides and hydraulic diameter.
    radius = h / (1.0 + 2 * h / WIDTH)
    speed = abs(velocity(h, q))
    re = np.maximum(4 * radius * speed / NU, 1.0)
    mix = np.clip((re - 2300) / 1700, 0.0, 1.0)
    # Since 64/Re also multiplies speed, evaluate its finite low-speed limit directly.
    rate = (1 - mix) * 2 * NU / np.maximum(radius, EPS) ** 2 + mix * 0.3164 * speed / (
        8 * np.maximum(radius, EPS) * re**0.25
    )
    return q / (1 + dt * rate)


def raise_state(h, v, rise):
    """Recover both steady branches of the head-discharge relation on a step."""
    q = h * v
    energy = h + 0.5 * v * v / G - rise
    depth = np.maximum(0.0, h - rise)
    speed = v.copy()
    active = (h > EPS) & (abs(q) > 1e-14)
    # Cr = 1 at the minimum specific energy, 1.5 times critical depth.
    real = active & (energy >= 1.5 * np.cbrt(q * q / G)) & (energy > EPS)
    solved = np.zeros_like(real)
    if real.any():
        ix = np.flatnonzero(real)
        e = energy[ix]
        discharge = q[ix]
        arg = 1 - 6.75 * discharge**2 / (G * e**3)
        supercrit = v[ix] ** 2 > G * h[ix]
        angle = np.arccos(np.clip(arg, -1.0, 1.0))
        root = e / 3 * (1 + 2 * np.cos((angle + 4 * np.pi * supercrit) / 3))
        u = discharge / np.maximum(root, EPS)
        ok = (root > EPS) & (
            abs(root + 0.5 * u * u / G - e) < 1e-8 * np.maximum(1.0, e)
        )
        depth[ix[ok]] = root[ok]
        speed[ix[ok]] = u[ok]
        solved[ix[ok]] = True
        count = int(ok.sum())
    else:
        count = 0
    return depth, speed, count, int(active.sum()) - count, solved


def reflected(h, u):
    # HLL momentum flux for a mirrored velocity pair, positive velocity into wall.
    return max(0.0, h * (0.5 * G * h + u * u + (abs(u) + sqrt(G * h)) * u))


class Faces:
    def __init__(self, z, config):
        self.c = config
        b = np.r_[z[0], z, z[-1]]
        self.z = b
        self.crest = np.maximum(b[1:], b[:-1])
        self.steps = np.flatnonzero(np.diff(b))
        self.left = np.diff(b)[self.steps] > 0
        self.donors = self.steps + (~self.left)
        self.rise = abs(np.diff(b)[self.steps])
        self.gate = round(DAM / config.dx)
        self.used = 0
        self.fallback = 0

    def step(self, h, q, dt, time, boundary="out"):
        c = self.c
        vel = velocity(h, q)
        through = boundary == "through"
        close = boundary == "closed"
        u = np.r_[
            vel[0] if through else -vel[0],
            vel,
            (-vel[-1] if close else max(0.0, vel[-1])),
        ]
        a = np.r_[h[0], h, h[-1]]
        b = self.z
        l = np.maximum(0.0, a[:-1] + b[:-1] - self.crest)
        r = np.maximum(0.0, a[1:] + b[1:] - self.crest)
        ul, ur = u[:-1].copy(), u[1:].copy()
        kinetic_l = kinetic_r = 0.0
        if c.head and self.steps.size:
            j = self.donors
            depth, speed, good, fell, restored = raise_state(a[j], u[j], self.rise)
            self.used += good
            self.fallback += fell
            left, right = self.left, ~self.left
            jl, jr = self.steps[left], self.steps[right]
            l[jl], ul[jl] = depth[left], speed[left]
            r[jr], ur[jr] = depth[right], speed[right]
            # The source on the raised face restores the removed normal stress.
            # Hydrostatic fallbacks use the original pressure correction only.
            shift = np.where(restored, a[j] * u[j] ** 2 - depth * speed**2, 0.0)
            kinetic_l = np.zeros_like(l)
            kinetic_r = np.zeros_like(r)
            kinetic_l[jl], kinetic_r[jr] = shift[left], shift[right]
        cl, cr = np.sqrt(G * l), np.sqrt(G * r)
        sl = np.minimum(
            0.0, np.where(l <= EPS, ur - 2 * cr, np.minimum(ul - cl, ur - cr))
        )
        sr = np.maximum(
            0.0, np.where(r <= EPS, ul + 2 * cl, np.maximum(ul + cl, ur + cr))
        )
        weight = 1.0 / np.maximum(sr - sl, 1e-25)
        mass = (sr * l * ul - sl * r * ur + sr * sl * (r - l)) * weight
        force = (
            sr * l * (ul * ul + 0.5 * G * l)
            - sl * r * (ur * ur + 0.5 * G * r)
            + sr * sl * (r * ur - l * ul)
        ) * weight
        if not through:
            mass[0] = 0.0
        if close:
            mass[-1] = 0.0
        else:
            mass[-1] = h[-1] * u[-1]
            force[-1] = h[-1] * (u[-1] ** 2 + 0.5 * G * h[-1])
        # Subtract identical cell pressure at each side before differencing.
        fl = force - 0.5 * G * l**2 + kinetic_l
        fr = force - 0.5 * G * r**2 + kinetic_r
        if time < c.lift:
            g = self.gate
            aperture = DEPTH * time / c.lift
            portion = min(1.0, aperture / max(l[g], r[g], EPS))
            mass[g] *= portion
            fl[g] = portion * fl[g] + (1 - portion) * (
                reflected(l[g], ul[g]) - 0.5 * G * l[g] ** 2
            )
            fr[g] = portion * fr[g] + (1 - portion) * (
                reflected(r[g], -ur[g]) - 0.5 * G * r[g] ** 2
            )
        updated = h - (dt / c.dx) * np.diff(mass)
        momentum = q - (dt / c.dx) * (fl[1:] - fr[:-1])
        momentum[updated <= EPS] = 0.0
        if c.drag:
            momentum = shear(updated, momentum, dt)
        return updated, momentum, mass[-1] - mass[0]


def run(r, c):
    x = (np.arange(round(LENGTH / c.dx)) + 0.5) * c.dx
    z = integrated_bed(x, c.dx, r) if c.mean_bed else bed(x, r)
    faces = Faces(z, c)
    h = np.where(x < DAM, DEPTH, 0.0)
    q = np.zeros_like(h)
    initial = float(h.sum() * c.dx * WIDTH)
    assert abs(initial - DAM * DEPTH * WIDTH) < 1e-10
    elapsed = out = max_loss = minimum = 0.0
    n = 0
    obs = []
    for t in TIMES:
        while t - elapsed > 1e-12:
            speed = float(abs(velocity(h, q)).max())
            wave = sqrt(G * max(float(h.max()), 0.01))
            if speed > 200 or n >= 100000:
                raise ArithmeticError(f"unstable at {elapsed:.8g} s")
            dt = min(c.scale * c.dx * (0.45 / (speed + 2 * wave)), t - elapsed)
            h, q, f = faces.step(h, q, dt, elapsed + 0.5 * dt)
            if (
                min(float(h.min()), 0.0) < -EPS
                or not np.isfinite(h).all()
                or not np.isfinite(q).all()
            ):
                raise ArithmeticError(f"inadmissible at {elapsed:.8g} s")
            minimum = min(minimum, float(h.min()))
            np.maximum(h, 0.0, out=h)
            elapsed += dt
            out += f * WIDTH * dt
            n += 1
            max_loss = max(max_loss, abs(initial - h.sum() * c.dx * WIDTH - out))
        obs.append(np.maximum(0.0, np.interp(LOC, x, z + h) - bed(LOC, r)))
    if max_loss > 1e-9 or not 0 <= out <= initial:
        raise ArithmeticError("water balance")
    return np.array(obs), {
        "steps": n,
        "initial_m3": initial,
        "out_m3": float(out),
        "min_depth_m": minimum,
        "max_budget_m3": float(max_loss),
        "head_steps": faces.used,
        "hydrostatic_fallback": faces.fallback,
    }
