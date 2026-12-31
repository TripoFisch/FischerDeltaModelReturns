"""Time-resolved conservative exchange of a newly supplied heat anomaly."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from march_inputs import BLOCK
from penetration import profile

FLOOR = 1.0e-5
MIXED = ("diffusion", "wind", "contact")
LIGHT = ("surface", "mixed", *MIXED)
ALL = (*LIGHT, "locked_surface", "locked_diffusion")


def diffusivity(depth, delta, rho, sigma, wind, bed):
    """Interface mixing approximation from velocity shear and initial density."""
    layer = sigma[:, None] * depth
    dz = 0.5 * (layer[:-1] + layer[1:])
    fraction = np.cumsum(sigma)[:-1, None]
    ensure(
        delta.shape == dz.shape
        and np.all(delta >= 0)
        and np.all(dz > 0)
        and np.all(rho > 0)
        and np.all(wind >= 0)
        and np.all(bed >= 0),
        "invalid mixing inputs",
    )
    n2 = 9.81 * np.maximum(0.0, np.diff(rho, axis=0)) / (0.5 * (rho[:-1] + rho[1:]) * dz)
    s2 = delta / dz**2
    ri = n2 / np.maximum(s2, 1.0e-14)
    phi = 1.0 / (1.0 + 5.0 * ri)
    air = 1.2 * (0.8 + 0.065 * wind) * 1.0e-3 * wind**2
    star = np.sqrt(air / np.maximum(rho[0], 990.0))
    upper = (1.0 - fraction) * star**3
    lower = fraction * bed**1.5

    def pp(power):
        neutral = depth * np.cbrt(power) / 15.0
        return (neutral * phi**2 + 0.0001) * phi + FLOOR

    return SimpleNamespace(dz=dz, fraction=fraction, ri=ri, full=pp(upper + lower), wind=pp(upper))


def turnover(plan, midpoint, k, n):
    """Horizontal through-flow of each pressure group. Ignore vertical links."""
    a, b = plan.L, plan.R
    keep = (a // n) == (b // n)
    signed = 0.5 * (plan.Q[k, 0] - plan.Q[k, 1] + plan.Q[k + 1, 0] - plan.Q[k + 1, 1])
    half = 0.5 * abs(signed[keep])
    size = len(midpoint)
    exchange = np.bincount(a[keep], half, minlength=size) + np.bincount(
        b[keep], half, minlength=size
    )
    time = np.divide(midpoint, exchange, out=np.full_like(midpoint, np.inf), where=exchange > 0)
    return np.minimum(time, (k + 0.5) * plan.block).reshape(-1, n)


def exposure(coeff, depth, residence):
    """Keep background exchange even when turbulence cannot reach an interface."""
    up = residence[0] / (depth * coeff.fraction) ** 2
    down = residence[-1] / (depth * (1.0 - coeff.fraction)) ** 2
    degree = -np.expm1(-coeff.full * np.maximum(up, down))
    ensure(np.min(degree) >= 0.0 and np.max(degree) <= 1.0, "invalid exposure")
    return FLOOR + degree * (coeff.full - FLOOR)


def contact(plan, initial, group, area, sigma, offset):
    groups = len(sigma)
    n = len(area)
    depth0 = plan.V[0].reshape(groups, n).sum(0) / area
    rho = profile(initial, sigma, depth0, group.wind).rho
    matrix = []
    diagnostics = []
    ensure(plan.block == BLOCK and groups == 4, "unknown time or layer support")
    for k, count in enumerate(plan.counts):
        j = k + offset
        time = group.info["stress_intervals"][j]
        ensure(2 * time <= j < 2 * (time + 4), "future bed stress")
        middle = 0.5 * (plan.V[k] + plan.V[k + 1])
        depth = middle.reshape(groups, n).sum(0) / area
        coeff = diffusivity(depth, group.shear[j], rho, sigma, group.wind, group.stress[time])
        age = turnover(plan, middle, k, n)
        limited = exposure(coeff, depth, age)
        rates = np.stack([coeff.full, coeff.wind, limited])
        matrix.append(rates * area * (plan.block / count) / coeff.dz)
        diagnostics.append(
            np.vstack([rates.mean(axis=1), age[0], age[-1], np.sqrt(group.stress[time])])
        )
    return np.stack(matrix), np.stack(diagnostics).mean(0)


def implicit(field, water, conductance):
    """No-flux top and bottom, implicit tridiagonal solve in every column."""
    ensure(
        field.shape == water.shape
        and field.shape[0] == 4
        and conductance.shape == field[1:].shape
        and np.all(conductance >= 0.0)
        and np.all(water > 0),
        "invalid implicit system",
    )
    diagonal = water.copy()
    diagonal[:-1] += conductance
    diagonal[1:] += conductance
    rhs = water * field
    for j in range(1, len(field)):
        gain = conductance[j - 1] / diagonal[j - 1]
        diagonal[j] -= gain * conductance[j - 1]
        rhs[j] += gain * rhs[j - 1]
    ensure(np.min(diagonal) > 0.0, "lost positive diagonal")
    updated = np.empty_like(rhs)
    updated[-1] = rhs[-1] / diagonal[-1]
    for j in range(len(field) - 2, -1, -1):
        updated[j] = (rhs[j] + conductance[j] * updated[j + 1]) / diagonal[j]
    # Positive exchange carries added temperature down the interface.
    carried = conductance * (updated[:-1] - updated[1:])
    delta = water * (updated - field)
    delta[:-1] += carried
    delta[1:] -= carried
    scale = water.sum(axis=0) * np.max(abs(field), axis=0)
    balance = float(np.max(abs(delta) / np.maximum(scale, 1.0)))
    excess = float(
        max(
            0.0,
            np.max(updated.max(axis=0) - field.max(axis=0)),
            np.max(field.min(axis=0) - updated.min(axis=0)),
        )
    )
    ensure(balance < 5e-11 and excess < 1e-9, "implicit heat check")
    return updated, carried[-1], balance, excess


def return_to_middle(field, water, original):
    """Diagnostic only. Quantify forced heat removal from the deepest group."""
    forced = water[-1] * field[-1]
    jump = field[-1] - field[-2]
    contrast = jump + original[-1] - original[-2]
    # Positive means heat travels from the deepest group toward the surface.
    # A negative product is uphill even before the corrective transfer.
    opposed = np.where(forced * contrast < 0.0, abs(forced), 0.0)
    against = np.where(forced * jump < 0.0, abs(forced), 0.0)
    change = forced * (1.0 / water[-1] + 1.0 / water[-2])
    beyond = np.where(forced * (contrast - change) < 0.0, abs(forced), 0.0)
    field[-2] += forced / water[-2]
    field[-1] = 0.0
    return forced, opposed, against, beyond
