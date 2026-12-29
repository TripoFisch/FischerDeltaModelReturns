"""Thermal admittance and synthetic aperture exchange. Targets never enter."""

from datetime import datetime, timedelta

import numpy as np

from moorings import COORDS, known, read
from moorings import heat_core as heat

HOUR = 3600.0
OMEGA = 2 * np.pi / (24 * HOUR)
MAX_D = 12.0
MIN_D = 0.5
LAYER = ("admit", "phase", "survey", "weak_absorb", "strong_absorb")
ACCESS = (
    "ocean",
    "fixed_mean",
    "fixed_start",
    "weak_tide",
    "strong_tide",
    "norm",
    "coarse",
    "sleeve",
    "joint",
)
NEW = LAYER + ACCESS
ALL = heat.ALL + NEW
trial = heat.trial


def amplitude(date, latitude, fraction):
    initial = datetime.strptime(date, "%Y%m%d%H")
    jd = np.array(
        [(initial - timedelta(days=k)).timetuple().tm_yday for k in range(1, 15)]
    )
    phi = np.radians(latitude)
    orbit = 2 * np.pi * jd / 365.0
    ratio = 1 + 0.033 * np.cos(orbit)
    dec = 0.409 * np.sin(orbit - 1.39)
    a = np.sin(phi) * np.sin(dec)
    b = np.cos(phi) * np.cos(dec)
    limit = np.arccos(-a / b)
    moment = 2 * a * np.sin(limit) + b * (limit + np.sin(limit) * np.cos(limit))
    return float(fraction * 0.0820 * 1.0e6 / 60 / np.pi * np.mean(ratio * moment))


def depth_for(flux, observed, rate=heat.RATE):
    c = heat.CAPACITY
    g = heat.G
    r = rate / HOUR
    if observed < 1.0e-10:
        return MAX_D
    # For X=heat capacity per plan area, solve
    #   (omega²+r²) X² + 2Gr X + G² - (flux/amplitude)² = 0
    power = (flux / observed) ** 2 - g * g
    if power <= 0:
        return MIN_D
    x = power / (g * r + np.sqrt((g * r) ** 2 + (OMEGA**2 + r * r) * power))
    return float(np.clip(x / c, MIN_D, MAX_D))


def solar_lag(depth):
    c = heat.CAPACITY * depth
    return np.arctan2(OMEGA * c, heat.G + c * heat.RATE / HOUR) / (OMEGA * HOUR)


def infer(date, site, temperature, times):
    lon, lat = COORDS[site]
    x = trial.features(times, trial.COMBINED)
    coefficients = trial.fit(temperature, x)
    a, b = coefficients[1], coefficients[5]
    measured = float(np.hypot(a, b))
    maximum = float(np.arctan2(b, a) / (OMEGA * HOUR) % 24)
    estimate = {}
    for method, fraction in (
        ("admit", 0.5),
        ("weak_absorb", 0.4),
        ("strong_absorb", 0.6),
    ):
        flux = amplitude(date, lat, fraction)
        estimate[method] = depth_for(flux, measured)
    lag = solar_lag(estimate["admit"])
    meridian = (12.0 - lon / 15) % 24
    offset = (maximum - meridian - lag + 12) % 24 - 12
    estimate["phase"] = 2.0 if abs(offset) > 3.0 else estimate["admit"]
    return estimate, {
        "amplitude_C": measured,
        "time_high_h_mod_24": maximum,
        "solar_noon_h": meridian,
        "expected_lag_h": float(lag),
        "offset_h": float(offset),
        "flux_W_m2": amplitude(date, lat, 0.5),
    }


def network():
    hydro = read("excursion")
    options = {}
    for site in COORDS:
        rates = {}
        for key, grid, mode, strength in (
            ("ocean", "full", "projected", "0.6"),
            ("weak_tide", "full", "projected", "0.3"),
            ("strong_tide", "full", "projected", "0.9"),
            ("norm", "full", "upper_speed", "0.6"),
            ("coarse", "original", "projected", "0.6"),
            ("sleeve", "sleeve", "projected", "0.6"),
        ):
            path = hydro["grids"][grid]["paths"][site]
            if path["supported"]:
                rates[key] = path[mode]["weight"][strength] * 2.0 / hydro["period_h"]
            else:
                rates[key] = 0.0
        geometry = known("geometry")["grids"]["full"]["fields"]["hydraulic"]["sites"][
            site
        ]
        depth = geometry["inside_depth_m"] if geometry["zero_wet"] else 2.0
        options[site] = {
            "supported": geometry["zero_wet"],
            "survey": depth,
            "rates_per_hour": rates,
        }
    return options


def estimates(date, site, history, source, stress, day, net):
    train, hist, query = history
    existing, inputs = heat.predict(
        date, COORDS[site][1], train, hist, query, source, site, stress, day
    )
    fitted = existing.copy()
    depth, solar = infer(date, site, train, hist)
    depth["survey"] = net["survey"]
    start = inputs["initial"]
    mean = inputs["background"]
    shape = existing["mixed"] - mean
    forcing = np.repeat(
        np.array(inputs["daily_air_C"])
        + (0.5 * np.array(inputs["radiation_W_m2"]) - 100.0) / heat.G,
        96,
    )
    relax = mean + (start - mean) * np.exp(-heat.MID / 168.0)
    notes = {}

    def exposure(key, d, rate, outside):
        temp, meta = heat.single(
            start, forcing, heat.G * HOUR / (heat.CAPACITY * d), query, outside, rate
        )
        notes[key] = meta
        fitted[key] = temp + shape

    for key, d in depth.items():
        exposure(key, d, heat.RATE, relax)
    for key, additional in net["rates_per_hour"].items():
        exposure(key, 2.0, heat.RATE + additional, relax)
    total = heat.RATE + net["rates_per_hour"]["ocean"]
    if net["supported"]:
        exposure("fixed_mean", 2.0, total, mean)
        exposure("fixed_start", 2.0, total, start)
    else:
        for key in ("fixed_mean", "fixed_start"):
            fitted[key] = existing["slow"].copy()
        for key in ACCESS[:-1]:
            assert np.allclose(fitted[key], existing["slow"], rtol=0, atol=1.0e-10)
    exposure("joint", depth["admit"], total, relax)
    assert set(fitted) == set(ALL)
    summary = {
        "depth_m": depth,
        "solar": solar,
        "models": notes,
        "max_heat_error_C": max(
            r["max_error_C"]
            for r in list(notes.values()) + list(inputs["budget"].values())
        ),
    }
    return fitted, summary


def check():
    test = []
    for d in (0.5, 1.0, 2.0, 4.0, 6.0, 9.0, 12.0):
        for moment in (50.0, 150.0, 300.0):
            c = heat.CAPACITY * d
            rate = heat.RATE / HOUR
            z = complex(heat.G + c * rate, OMEGA * c)
            temp = moment / z
            lag = -np.angle(temp) / (OMEGA * HOUR)
            test.append(
                [abs(depth_for(moment, abs(temp)) - d), abs(solar_lag(d) - lag)]
            )
    assert depth_for(100.0, 0.0) == 12.0 and depth_for(10.0, 15.0) == 0.5
    error = np.max(test, axis=0)
    assert error.max() < 1.0e-12
    return {
        "synthetics": len(test),
        "max_depth_error_m": float(error[0]),
        "max_phase_error_h": float(error[1]),
    }
