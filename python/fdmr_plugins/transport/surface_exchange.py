"""Air-water heat and finite-bed fine sediment exchange on stepped channel water.

Each step follows conservative advection. A mixed cross section supplies
top width and wetted perimeter, while concentrations remain cell-specific.
The bed is a mass in kg per cell, never kg per changing wetted area.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from fdmr_plugins.river_routing import heat


@dataclass
class Sections:
    surface: np.ndarray  # m2 by water record and channel
    perimeter: np.ndarray  # m
    manning: np.ndarray


def sections(channels, stages, water):
    """Average the solver's section tables along each reach with endpoint half weights."""
    surface = np.empty(water.volume.shape)
    perimeter = np.empty_like(surface)
    manning = np.empty(surface.shape[1])
    if len(channels) != surface.shape[1]:
        raise ValueError("channel geometry and water differ")
    for j, (channel, z) in enumerate(zip(channels, stages, strict=True)):
        length, manning[j], profiles = channel[2:5]
        if z.shape != (water.records, len(profiles)) or len(profiles) < 2:
            raise ValueError("stage profiles do not match cross sections")
        w = np.zeros(water.records)
        p = np.zeros_like(w)
        for i, (levels, widths, perimeters) in enumerate(profiles):
            level = z[:, i]
            weight = (0.5 if i in (0, len(profiles) - 1) else 1.) / (len(profiles) - 1)
            w += weight * np.interp(level, levels, widths, left=0.)
            p += weight * (np.interp(level, levels, perimeters, left=0.) + 2 * np.maximum(level - levels[-1], 0))
        surface[:, j] = length * w
        perimeter[:, j] = p
    if any(not np.isfinite(x).all() or np.any(x < 0) for x in (surface, perimeter, manning)):
        raise ValueError("unsupported channel section")
    return Sections(surface, perimeter, manning)


class Atmosphere:
    """Net radiation, conduction and evaporation using the river heat budget."""

    def __init__(self, weather, clock, scalars):
        self.air = weather["air_temperature"]
        self.dew = weather["dew_point"]
        self.wind = weather["wind_speed"]
        self.cloud = weather["cloud_cover"]
        # The input file uses positive west and feet. The heat module uses east and SI.
        self.sun = heat.sunlight(clock, scalars["lat"], -scalars["long"], scalars["elev"] * 0.3048, self.cloud)
        self.transferred = 0.

    def flux(self, record, water):
        return heat.net_flux(water, self.air[record], self.dew[record], self.wind[record],
                             self.sun[record], self.cloud[record])

    def step(self, record, tr, geometry, flow, dt):
        area = geometry.surface[record, tr.net.channel_of] / tr.net.n[tr.net.channel_of]
        # Very shallow cells need shorter surface updates. No heat through a dry face.
        rate = np.divide(area, tr.v * heat.RHO_CP, out=np.zeros_like(area), where=tr.v > 0)
        steps = max(1, int(np.ceil(rate.max() * dt * 100)))
        if steps > 1000:
            raise ValueError("thermal exchange unresolved at nearly dry section")
        for _ in range(steps):
            flux = self.flux(record, tr.c)
            delta = flux * rate * (dt / steps)
            self.transferred += float(delta @ tr.v)
            tr.c += delta

    def budget(self):
        return {"heat_J": self.transferred * heat.RHO_CP}


class MissingWeather(Atmosphere):
    """Post-issue equal flux blend for missing forecast weather only.

    Both laws see the same water column. The second uses the previous week's
    diurnal meteorology and neutral high-wind lake coefficients (Guseva et al.,
    doi:10.1029/2022JD037219). Free convection remains unresolved by that term.
    No change to the surface flux during initialization.
    """

    def __init__(self, weather, hourly, clock, scalars, issue):
        super().__init__(weather, clock, scalars)
        self.other = Atmosphere(hourly, clock, scalars)
        self.pressure = hourly["air_pressure"] * 100.  # hPa to Pa
        self.future = clock > issue

    def flux(self, record, water):
        original = super().flux(record, water)
        if not self.future[record]:
            return original
        other = self.other
        ta = other.air[record]
        cloud = other.cloud[record]
        air_vapour = heat.vapour_mmhg(other.dew[record])
        pressure = self.pressure[record]

        def humidity(mmhg):
            e = 133.322368 * mmhg
            return .622 * e / (pressure - .378 * e)

        q = humidity(air_vapour)
        rho = pressure / (287.05 * (ta + 273.15) * (1 + .608 * q))
        sensible = .0014 * 1005. * (water - ta)
        latent = .001 * (2.501e6 - 2370. * water) * (humidity(heat.vapour_mmhg(water)) - q)
        radiation = heat.radiation(water, ta, air_vapour, other.sun[record], cloud)
        alternate = radiation - rho * other.wind[record] * (sensible + latent)
        return .5 * (original + alternate)

    def budget(self):
        return {**super().budget(), "weather_extension": "equal_flux_weekly_cycle"}


class FineBed:
    """Exponential deposition and shear erosion limited by the previous bed inventory."""

    def __init__(self, cfg, net):
        self.ws, self.tau, self.coefficient = (float(cfg[k]) for k in ("sed_settling", "sed_tau_erosion", "ero_coef"))
        if (not cfg["sed_deposit_always"] or cfg["sed_bed_initial"] != 0
                or not np.isfinite([self.ws, self.tau, self.coefficient]).all()
                or self.ws <= 0 or self.tau <= 0 or self.coefficient < 0):
            raise ValueError("unsupported deposition law or initial inventory")
        self.bed = np.zeros(net.cells)
        self.eroded = self.deposited = self.transferred = 0.

    def step(self, record, tr, geometry, flow, dt):
        net = tr.net
        ch = net.channel_of
        top = geometry.surface[record, ch] / net.n[ch]
        cross = tr.v / net.dx
        # Cell-centred signed discharge. Squaring after interpolation preserves
        # opposite end currents and makes bed shear independent of flow direction.
        fraction = (np.arange(net.cells) - net.first[ch] + 0.5) / net.n[ch]
        q = flow[ch, 0] * (1. - fraction) + flow[ch, 1] * fraction
        inv = np.divide(1., cross, out=np.zeros_like(cross), where=cross > 0)
        shear = 9810. * (geometry.manning[ch] * q * inv) ** 2 * np.cbrt(geometry.perimeter[record, ch] * inv)
        erosion = np.minimum(self.bed, dt * top * self.coefficient * np.maximum(shear / self.tau - 1., 0.))
        # mg/L = g/m3. Convert once into kg, then return the mass change to the water.
        suspended = tr.c * tr.v / 1000.
        exponent = np.divide(-self.ws * dt * top, tr.v, out=np.zeros_like(top), where=tr.v > 0)
        deposit = suspended * -np.expm1(exponent)
        self.bed -= erosion
        self.bed += deposit
        tr.c[:] = np.divide(1000. * (suspended - deposit + erosion), tr.v,
                            out=np.zeros_like(top), where=tr.v > 0)
        self.eroded += float(erosion.sum())
        self.deposited += float(deposit.sum())
        self.transferred = -1000. * float(self.bed.sum())

    def budget(self):
        return {"deposited_kg": self.deposited, "eroded_kg": self.eroded, "bed_kg": float(self.bed.sum())}
