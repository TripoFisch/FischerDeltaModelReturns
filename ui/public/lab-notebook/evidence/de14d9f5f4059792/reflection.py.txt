"""Incidence-dependent absorbed shortwave. All changes apply after issue only."""

import numpy as np
from fdmr_plugins.river_routing import heat

MODES = ("reflection", "beam", "diffuse", "daily")


def direction(t, lat, lon):
    """Same solar time and declination as heat.sunlight. Unit vectors in ENU."""
    phi = np.deg2rad(lat)
    day = np.array([heat._doy(float(tick)) for tick in t])
    b = 2 * np.pi * (day - 81) / 364.0
    offset = 0.1645 * np.sin(2 * b) - 0.1255 * np.cos(b) - 0.025 * np.sin(b)
    w = np.pi / 12 * ((t % 86400) / 3600 + lon / 15 + offset - 12)
    dec = 0.409 * np.sin(2 * np.pi * day / 365 - 1.39)
    east = -np.cos(dec) * np.sin(w)
    north = np.sin(dec) * np.cos(phi) - np.cos(dec) * np.cos(w) * np.sin(phi)
    up = np.sin(dec) * np.sin(phi) + np.cos(dec) * np.cos(w) * np.cos(phi)
    return east, north, up


def fresnel(mu, index=4.0 / 3.0):
    """Average square amplitude of the two reflected polarizations."""
    if index <= 1 or np.min(mu) < 0 or np.max(mu) > 1:
        raise ValueError("Incidence or refractive index outside this scenario")
    ct = np.sqrt(1.0 - (1.0 - mu**2) / index**2)
    s = (mu - index * ct) / (mu + index * ct)
    p = (index * mu - ct) / (index * mu + ct)
    return 0.5 * (s * s + p * p)


def sky_reflection():
    # Radiance times projected solid angle gives probability 2 mu dmu.
    x, w = np.polynomial.legendre.leggauss(32)
    mu = (1.0 + x) / 2.0
    return float(w @ (mu * fresnel(mu)))


def solar(clock, air, at, cfg):
    s = cfg["temperature"]["scalars"]
    t = clock[at + 1 :]
    east, north, up = direction(t, s["lat"], -s["long"])
    np.testing.assert_allclose(east**2 + north**2 + up**2, 1.0, atol=1.0e-12)
    day = np.array([heat._doy(float(tick)) for tick in t])
    young = heat.GSC * (1 + 0.033 * np.cos(2 * np.pi * day / 365)) * np.maximum(up, 0.0)
    sky = np.clip(air.cloud[at + 1 :], 0.0, 1.0)
    target = young * (0.75 + 2.0e-5 * 0.3048 * s["elev"]) * (1.0 - 0.65 * sky**2)
    sun = air.sun[at + 1 :]
    np.testing.assert_allclose(sun, target, atol=1.0e-9, rtol=1.0e-12)
    return t, sun, sky, east, north, up


def fractions(mu, cloud, sun, t, area):
    flat = sky_reflection()
    beam = fresnel(np.clip(mu, 0.0, 1.0))
    reflection = (1.0 - cloud) * beam + cloud * flat
    daily = reflection.copy()
    energy = sun * area
    dates = t // 86400
    for v in np.unique(dates):
        where = v == dates
        totals = energy[where]
        if totals.sum():
            daily[where] = totals @ reflection[where] / totals.sum()
    assert abs(energy @ (reflection - daily)) < 1.0e-12 * energy.sum()
    return {
        "reflection": reflection,
        "beam": beam,
        "diffuse": np.full_like(mu, flat),
        "daily": daily,
    }


def install(air, at, step, cell, delta):
    previous = air.flux

    def flux(i, temperature):
        old = previous(i, temperature)
        if i <= at:
            return old
        change = delta[i - at - 1]
        return old + (change if delta.ndim == 1 else change[cell])

    air.flux = flux
    return air


def prepare(air, cfg, g, w, sections, clock, at, mode):
    t, sun, cloud, _, _, up = solar(clock, air, at, cfg)
    surface = sections.surface[at + 1 :].sum(axis=1, dtype=float)
    alpha = fractions(up, cloud, sun, t, surface)[mode]
    assert np.min(alpha) >= 0 and np.max(alpha) <= 1
    delta = sun * (heat.ALBEDO - alpha)
    result = install(air, at, g.dt, g.net.channel_of, delta)

    def summary():
        total_incident = g.dt * (sun @ surface)
        reflected = g.dt * ((sun * alpha) @ surface)
        original = total_incident * (1.0 - heat.ALBEDO)
        change = g.dt * (delta @ surface)
        residual = abs(original + change + reflected - total_incident) / total_incident
        assert residual < 1.0e-10
        return {
            "incoming_J": total_incident,
            "reflected_J": reflected,
            "difference_J": change,
            "reflection": reflected / total_incident,
            "closure": residual,
            "steps": len(t),
            "change_W_m2": change / (surface.sum() * g.dt),
        }

    return result, summary
