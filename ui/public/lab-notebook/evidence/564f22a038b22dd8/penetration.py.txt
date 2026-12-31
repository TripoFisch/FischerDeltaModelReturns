"""Forecast-only hypotheses for how heat penetrates a column."""

from types import SimpleNamespace

import h5py
import numpy as np
from acquire import FIRST, ensure, name
from fdmr_plugins import temperature as thermal
from surface import WATER_RHO_CP


def winds(p):
    """Distribute face wind speed over the same nodal median areas as the water."""
    # read_flux() has already verified the exact file SHA and start time.
    with h5py.File(p.a.raw / name(FIRST)) as data:
        parts = []
        for field, tag in (
            ("uwind_speed", b"Eastward Wind Velocity"),
            ("vwind_speed", b"Northward Wind Velocity"),
        ):
            x = data[field]
            ensure(
                x.attrs["location"] == b"face"
                and x.attrs["units"] == b"meters s-1"
                and x.attrs["long_name"] == tag
                and x.shape == (1, 102264),
                "unsupported wind",
            )
            parts.append(x[0].astype(float))
    wind = np.hypot(*parts)
    ensure(np.all(np.isfinite(wind)) and np.max(wind) < 100.0, "invalid wind")
    mesh = p.env.data.fine
    tri = mesh.tri
    xyz = mesh.xy[tri]
    a = xyz[:, 1] - xyz[:, 0]
    b = xyz[:, 2] - xyz[:, 0]
    third = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 6.0

    def partition(values):
        return np.bincount(tri.ravel(), np.repeat(third * values, 3), minlength=len(mesh.xy))

    support = partition(np.ones_like(wind))
    ensure(
        np.allclose(support, p.env.t.dual_area, rtol=1.0e-8, atol=1.0e-4), "different wind geometry"
    )
    return (p.g.G @ partition(wind)) / (p.g.G @ support)


def profile(initial, sigma, depth, wind):
    """Evaluate initial EOS80 density using the project equation of state."""
    n = len(sigma)
    salt, t = initial.reshape(2, n, -1)
    rho = np.vectorize(thermal._eos80_density, otypes=[float])(salt, t)
    ensure(
        np.all((rho > 900.0) & (rho < 1100.0)) and np.all(depth > 0.0), "column density or depth"
    )
    return scales(rho, sigma, depth, wind)


def scales(rho, sigma, depth, wind):
    ensure(
        rho.shape == (len(sigma), len(depth))
        and wind.shape == depth.shape
        and np.all(wind >= 0.0)
        and np.all(sigma > 0.0)
        and np.allclose(sigma.sum(), 1.0),
        "invalid profile",
    )
    h = sigma[:, None] * depth
    H = np.cumsum(h, axis=0)
    mean_rho = np.cumsum(h * rho, axis=0) / H
    drag = (0.8 + 0.065 * wind) * 1.0e-3
    tau = 1.2 * drag * wind**2
    star = np.sqrt(tau / np.maximum(rho[0], 990.0))
    rate = thermal.KRAUS_TURNER_EFFICIENCY * star**3
    contrast = rho[1:] - mean_rho[:-1]
    gprime = 9.81 * contrast / rho[1:]
    stable = contrast > 1.0e-9
    denom = np.maximum(gprime * H[:-1], 4.0 * star**2)
    inverse = np.divide(rate, denom * h[1:], out=np.zeros_like(contrast), where=stable)
    # Potential needed to mix the upper j layers. Positive z points downward.
    # Removing the first density before subtraction reduces cancellation.
    z = H - 0.5 * h
    weighted = (rho - rho[0]) * h
    energy = 9.81 * (np.cumsum(weighted * z, axis=0) - 0.5 * H * np.cumsum(weighted, axis=0))
    barrier = np.maximum.accumulate(np.maximum(energy, 0.0), axis=0)
    barrier[barrier < 1.0e-9] = 0.0
    return SimpleNamespace(
        inverse=inverse,
        stable=stable,
        barrier=barrier,
        power=rate * rho[0],
        sigma=sigma,
        depth=depth,
        rho=rho,
        wind=wind,
    )


def deposit(c, elapsed):
    """Both allocations integrate to exactly one column heat input."""
    ensure(elapsed >= 0.0, "negative wind work")
    sigma = c.sigma[:, None]
    accessible = np.where(c.stable, -np.expm1(-elapsed * c.inverse), 1.0)
    weights = np.vstack([np.ones_like(c.power), np.cumprod(accessible, axis=0)]) * sigma
    kt = weights / weights.sum(axis=0)
    penetration = np.divide(
        elapsed * c.power, c.barrier, out=np.ones_like(c.barrier), where=c.barrier > 0.0
    )
    penetration = np.minimum(penetration, 1.0)
    stop = penetration - np.vstack([penetration[1:], np.zeros_like(c.power)])
    fractions = stop / sigma.cumsum(0)
    pooled = sigma * np.cumsum(fractions[::-1], axis=0)[::-1]
    for values in (kt, pooled):
        ensure(
            np.all(values >= 0.0) and np.max(abs(values.sum(0) - 1.0)) < 1.0e-11, "heat deposition"
        )
    return kt, pooled


def derivative(water, wind):
    """Negative derivative of heat into water at fixed wind and atmosphere."""
    evap = (
        thermal.WIND_EVAP_BASE_KPA + thermal.WIND_EVAP_QUAD_KPA * (wind * 0.7 ** (1.0 / 7.0)) ** 2
    )
    ensure(np.all((water > -40.0) & (water < 60.0)), "derivative out of range")
    gradient = thermal.saturation_vapour_pressure_kpa(water) * 17.27 * 237.3 / (237.3 + water) ** 2
    thermal_loss = 4.0 * thermal.STEFAN_BOLTZMANN * thermal.WATER_EMISSIVITY * (water + 273.15) ** 3
    return thermal_loss + evap * (thermal.BOWEN_KPA_PER_C + gradient)


def feedback(entry, anchor, beta, prescribed, top_weight, area, dt, volume):
    # q = prescribed - beta*(T_new-anchor), with T_new = entry + coefficient*q.
    slope = top_weight * area * dt / (WATER_RHO_CP * volume)
    ensure(np.min(beta) >= 0.0 and np.min(slope) >= 0.0, "negative conductance")
    return (prescribed - beta * (entry - anchor)) / (1.0 + slope * beta)
