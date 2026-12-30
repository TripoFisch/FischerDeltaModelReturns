"""Constant-width diagnostics, isolated from the native coupled model."""

import math

import numpy as np
from measure import LOC, TIMES
from scipy.linalg import solve_banded

G = 9.81
DAM = 1.52
SILL = 2.52
WIDTH = 0.30
DEPTH = 0.30
LENGTH = 6.0
MODES = ("explicit", "implicit", "thin", "hll")


def bed(x, r):
    return np.sqrt(np.maximum(0.0, r * r - (x - SILL) ** 2))


def pooled(h, z):
    if not h.any():
        return 0.0
    lo, hi = 0.0, max(z) + max(h)
    volume = h.sum()
    for _ in range(48):
        mid = (lo + hi) / 2
        if np.maximum(mid - z, 0).sum() < volume:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def staggered(h, u, z, ratio, mode, closed):
    """Width-invariant reduction of the staggered x equations of shallow2d.rs."""
    theta = 0.0 if mode == "explicit" else 0.55
    cutoff = 0.001 if mode == "thin" else 0.01
    side = u[1:-1]
    eta = h + z
    face = np.maximum(eta[:-1], eta[1:]) - np.maximum(z[:-1], z[1:])
    on = (face >= cutoff) & (np.maximum(h[:-1], h[1:]) >= cutoff)
    # Forward advective tendency and old free-surface pressure.
    adv = side * np.where(side > 0, side - u[:-2], u[2:] - side)
    f = np.where(on, side - ratio * (adv + G * (1 - theta) * np.diff(eta)), 0.0)
    up = np.where(f > 0, h[:-1], np.where(f < 0, h[1:], np.maximum(h[:-1], h[1:])))
    out = 0.0 if closed else max(0.0, float(u[-2]))
    if theta:
        # Tridiagonal substitute for the two-dimensional sparse pressure solve.
        alpha = theta * G * ratio * on
        coupling = ratio * up * alpha
        band = np.zeros((3, h.size))
        band[0, 1:] = -coupling
        band[2, :-1] = -coupling
        band[1] = 1.0
        band[1, :-1] += coupling
        band[1, 1:] += coupling
        rhs = eta.copy()
        rhs[:-1] -= ratio * up * f
        rhs[1:] += ratio * up * f
        rhs[-1] -= ratio * out * h[-1]
        surface = solve_banded((1, 1), band, rhs, check_finite=False)
        f -= alpha * np.diff(surface)
    new = np.zeros_like(u)
    new[1:-1] = f
    new[-1] = out
    flux = new.copy()
    flux[1:-1] *= up
    flux[-1] *= h[-1]
    donor = ratio * (np.maximum(-flux[:-1], 0.0) + np.maximum(flux[1:], 0.0))
    limiter = np.minimum(1.0, h / np.maximum(donor, 1e-30))
    flux[1:-1] *= np.where(flux[1:-1] > 0, limiter[:-1], limiter[1:])
    flux[-1] *= limiter[-1]
    return h - ratio * np.diff(flux), new, flux[-1]


def velocity(h, q):
    return np.divide(q, h, out=np.zeros_like(h), where=h > 1e-10)


def hll(h, q, z, ratio, closed):
    """Two-wave Riemann flux plus pressure restoration at raised faces."""
    vel = velocity(h, q)
    u = np.r_[-vel[0], vel, (-vel[-1] if closed else max(0.0, vel[-1]))]
    a = np.r_[h[0], h, h[-1]]
    b = np.r_[z[0], z, z[-1]]
    crest = np.maximum(b[1:], b[:-1])
    l = np.maximum(0.0, a[:-1] + b[:-1] - crest)
    r = np.maximum(0.0, a[1:] + b[1:] - crest)
    ul, ur = u[:-1], u[1:]
    cl, cr = np.sqrt(G * l), np.sqrt(G * r)
    sl = np.minimum(
        0.0, np.where(l <= 1e-10, ur - 2 * cr, np.minimum(ul - cl, ur - cr))
    )
    sr = np.maximum(
        0.0, np.where(r <= 1e-10, ul + 2 * cl, np.maximum(ul + cl, ur + cr))
    )
    weight = 1.0 / np.maximum(sr - sl, 1e-25)
    mass = (sr * l * ul - sl * r * ur + sr * sl * (r - l)) * weight
    force = (
        sr * l * (ul * ul + 0.5 * G * l)
        - sl * r * (ur * ur + 0.5 * G * r)
        + sr * sl * (r * ur - l * ul)
    ) * weight
    mass[0] = 0.0
    if closed:
        mass[-1] = 0.0
    else:
        # Transmit the outward state with no exterior supply.
        mass[-1] = h[-1] * u[-1]
        force[-1] = h[-1] * (u[-1] ** 2 + 0.5 * G * h[-1])
    updated = h - ratio * np.diff(mass)
    # Cell pressure terms cancel, leaving the two reconstructed pressures.
    momentum = q - ratio * (
        (force[1:] - 0.5 * G * l[1:] ** 2) - (force[:-1] - 0.5 * G * r[:-1] ** 2)
    )
    momentum[updated <= 1e-10] = 0.0
    return updated, momentum, mass[-1]


def advance(h, m, z, dx, interval, mode, scale, closed):
    elapsed = 0.0
    released = 0.0
    lowest = float(h.min())
    steps = 0
    while interval - elapsed > 1e-12:
        speed = float(np.abs(velocity(h, m) if mode == "hll" else m).max())
        wave = math.sqrt(G * max(float(h.max()), 0.001 if mode == "thin" else 0.01))
        if speed > 200 or steps >= 100000:
            raise ArithmeticError("unstable step")
        if mode == "hll":
            factor = 0.45 / (speed + 2 * wave)
        elif mode == "explicit":
            factor = 0.5 / (speed + wave)
        else:
            factor = min(0.5 / max(speed, 1e-9), 5 / wave)
        dt = min(scale * dx * factor, interval - elapsed)
        if mode == "hll":
            h, m, f = hll(h, m, z, dt / dx, closed)
        else:
            h, m, f = staggered(h, m, z, dt / dx, mode, closed)
        lowest = min(lowest, float(h.min()))
        if lowest < -1e-10 or not np.isfinite(h).all() or not np.isfinite(m).all():
            raise ArithmeticError("inadmissible state")
        np.maximum(h, 0, out=h)
        released += dt * f * WIDTH
        steps += 1
        elapsed += dt
    return h, m, released, steps, lowest


def run(r, dx, mode, scale=1.0, delay=0.0, times=TIMES):
    x = (np.arange(round(LENGTH / dx)) + 0.5) * dx
    z = bed(x, r)
    h = np.where(x < DAM, DEPTH, 0.0)
    m = np.zeros(len(h) + (mode != "hll"))
    mass = float(h.sum() * dx * WIDTH)
    assert math.isclose(mass, DAM * DEPTH * WIDTH)
    end, total, loss, lowest, n = 0.0, 0.0, 0.0, 0.0, 0
    outputs = []
    levels = []
    station_bed = bed(LOC, r)
    for t in times:
        target = max(0.0, t - delay)
        h, m, f, count, low = advance(h, m, z, dx, target - end, mode, scale, False)
        lowest = min(lowest, low)
        n += count
        total += f
        loss = max(loss, abs(mass - h.sum() * dx * WIDTH - total))
        end = target
        outputs.append(np.maximum(0.0, np.interp(LOC, x, z + h) - station_bed))
        levels.append(np.maximum(0.0, pooled(h, z) - station_bed))
    assert loss < 1e-9
    return (
        np.array(outputs),
        np.array(levels),
        {
            "steps": n,
            "initial_m3": mass,
            "out_m3": float(total),
            "max_budget_m3": float(loss),
            "min_depth_m": lowest,
        },
    )
