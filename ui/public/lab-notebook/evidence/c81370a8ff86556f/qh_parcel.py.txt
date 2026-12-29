"""Parcel heat exchange over a prescribed travel time, within each day."""

from datetime import UTC, datetime

import numpy as np
from rr_energy import AREA, CAP, FALLBACK, U

DEPTH = 0.6
HOUR = 3600.0
HOURS = np.arange(1, 25)


def thermal_path(x, depth):
    f = x["history"][:, -1, 2:]
    q = f.sum(1)
    valid = np.isfinite(q) & (q > 0) & (f >= 0).all(1)
    value = np.where(valid, q, FALLBACK)
    tau = AREA * depth / (value * HOUR)
    retain = np.exp(-U * AREA / (CAP * value))
    return valid, tau, retain


def balance(x, depth, n):
    valid, tau, retain = thermal_path(x, depth)
    edge = tau[:, None] * np.arange(n + 1) / n
    centre = (edge[:, 1:] + edge[:, :-1]) / 2
    weights = -np.diff(np.exp(-U / (depth * CAP) * edge * HOUR), axis=1)
    assert (weights >= 0.0).all()
    residual = np.max(abs(retain + weights.sum(1) - 1))
    assert residual < 1e-12
    stay = retain * 13.0 + weights.sum(1) * 13.0
    np.testing.assert_allclose(stay, 13.0, rtol=0, atol=1e-10)
    return valid, tau, centre, weights, residual


def solar_position(x):
    date = np.array(
        [datetime.fromtimestamp(int(t), UTC).timetuple().tm_yday for t in x["start"]]
    )
    theta = 2 * np.pi * (date[:, None] + np.arange(14)) / 365
    distance = 1 + 0.033 * np.cos(theta)
    dec = 0.409 * np.sin(theta - 1.39)
    phi = np.deg2rad(39.468)
    return distance, np.sin(phi) * np.sin(dec), np.cos(phi) * np.cos(dec)


def diurnal(x, depth=DEPTH, n=32):
    valid, tau, mid, w, res = balance(x, depth, n)
    clock = (HOURS[None, :, None] - mid[:, None, :]) % 24
    # Within this day, interpolate the three dated weather values periodically.
    wh = 1 - np.abs(clock - 16) / 6.0
    middle = np.maximum(wh, 0)
    early = np.where(
        clock < 10,
        (clock + 2) / 12,
        np.where(clock < 16, (16 - clock) / 6, np.maximum(0, clock - 22) / 12),
    )
    late = 1 - middle - early
    assert min(early.min(), middle.min(), late.min()) >= -1e-10
    fractions = (np.stack((early, middle, late), axis=-1) * w[:, None, :, None]).sum(2)
    air = x["air"][:, 1:]
    assert air.shape == (len(tau), 14, 3)
    change = air @ fractions.swapaxes(1, 2)
    d, a, b = solar_position(x)
    cos = np.cos(np.pi * (clock - 12) / 12)
    top = (
        0.082
        * 1e6
        / 60
        * d[:, :, None]
        * (
            (
                np.maximum(
                    a[:, :, None, None] + b[:, :, None, None] * cos[:, None, :, :], 0
                )
                * w[:, None, None, :]
            ).sum(-1)
        )
    )
    absorb = 0.9 * top / U
    proxy = np.minimum(0.75, 0.16 * np.sqrt(np.ptp(air, axis=-1)))
    result = {
        "parcel": change + 0.75 * absorb,
        "sun": 0.75 * absorb,
        "air": change,
        "proxy": change + proxy[:, :, None] * absorb,
    }
    for k, v in result.items():
        result[k] = v - v.mean(-1, keepdims=True)
    info = {
        "count": valid.sum(),
        "residual": res,
        "travel_hours": np.quantile(tau[valid], [0, 0.1, 0.5, 0.9, 1]),
    }
    return result, valid, info
