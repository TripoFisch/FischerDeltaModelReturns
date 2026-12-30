"""Direct wind sensitivity, evaluated at the unperturbed channel temperatures."""

from types import SimpleNamespace

import numpy as np
from fdmr_plugins.river_routing import heat
from fdmr_plugins.transport.surface_exchange import MissingWeather


def reference(common, water, speed):
    """Evaluate production flux on the same L water state with either wind field."""
    air = MissingWeather.__new__(MissingWeather)
    values = {k: common[k][None, :, None] for k in ("air", "dew", "cloud", "sun")}
    values["wind"] = speed[None, :, :]
    for key, value in values.items():
        setattr(air, key, value)
    air.other = SimpleNamespace(**values)
    air.pressure = common["pressure"][None, :, None]
    air.future = [True]
    return air.flux(0, water)


def partition(common, water, wind_before, wind_after):
    """Signed change into water, W/m². Radiation cancels with all other inputs fixed."""
    temp = common["air"][:, None]
    pressure = common["pressure"][:, None]
    ea = heat.vapour_mmhg(common["dew"][:, None])
    ew = heat.vapour_mmhg(water)

    def humidity(mm):
        vapor = mm * 133.322368
        return 0.622 * vapor / (pressure - 0.378 * vapor)

    q = humidity(ea)
    density = pressure / (287.05 * (temp + 273.15) * (1 + 0.608 * q))
    # Wind dependence of the empirical term is quadratic. The bulk term is linear.
    dk = 0.95 * heat.CAL_CM2_D * heat.WIND_7M**2 * (wind_after**2 - wind_before**2)
    dv = density * (wind_after - wind_before)
    sensible = -0.5 * (water - temp) * (heat.BOWEN * dk + 0.0014 * 1005 * dv)
    latent = -0.5 * ((ew - ea) * dk + 0.001 * (2.501e6 - 2370 * water) * (humidity(ew) - q) * dv)
    measured = reference(common, water, wind_after) - reference(common, water, wind_before)
    mismatch = float(abs(latent + sensible - measured).max())
    assert mismatch < 1e-9 and np.isfinite(measured).all()
    return latent, sensible, mismatch


def diagnostics(common, data, receipt):
    hours = (common["times"] - receipt["issue"]) / 3600
    assert np.array_equal(data["times"], common["times"])
    assert np.array_equal(data["sites"], common["sites"])
    np.testing.assert_array_equal(common["L"][:, 0], common["wind"])
    water = data["L"].astype(float)
    rows = {}
    for mode in ("V", "S", "Q"):
        before = common["L"]
        after = common[mode]
        latent, sensible, closure = partition(common, water, before, after)
        delta = data[mode].astype(float) - water
        diagnostics = {
            "speed": after - before,
            "latent": latent,
            "sensible": sensible,
            "net": latent + sensible,
            "water": delta,
            "abs_water": abs(delta),
            "aligned": data["aligned"].astype(float) - water,
            "raw_wind": data["wind_raw"].astype(float) - water,
        }
        logs = rows[mode] = {"closure": closure, "periods": {}}
        for name, stop in (("day1", 24), ("three_days", 72), ("week", 168), ("full", receipt["supported_h"])):
            keep = hours <= stop
            assert keep.sum() == stop * 4
            logs["periods"][name] = {
                str(site): {field: float(np.mean(series[keep, j])) for field, series in diagnostics.items()}
                for j, site in enumerate(data["sites"])
            }
    return rows
