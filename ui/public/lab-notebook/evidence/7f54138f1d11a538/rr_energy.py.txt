"""Water and energy scenarios. No information from later observations enters here."""

from datetime import UTC, datetime

import numpy as np

CAP = 4.186e6
AREA = 0.35e6
U = 20.0
LEAD = np.arange(1, 15)[None, :]
FALLBACK = 600 * 0.028316846592


def change(x):
    return x[:, 1:] - x[:, :1]


def light(t, met):
    # Three air samples cannot measure actual solar energy or cloud cover.
    day = np.array(
        [datetime.fromtimestamp(int(u - 86400), UTC).timetuple().tm_yday for u in t]
    )[:, None]
    theta = 2 * np.pi * (day + np.arange(15)) / 365.0
    dr = 1 + 0.033 * np.cos(theta)
    dec = 0.409 * np.sin(theta - 1.39)
    lat = np.deg2rad(39.468)
    h = np.arccos(-np.tan(lat) * np.tan(dec))
    top = (
        (0.082 * 1e6 / 60 / np.pi)
        * dr
        * (h * np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.sin(h))
    )
    clear = 0.75 * top
    proxy = np.minimum(clear, 0.16 * top * np.sqrt(np.ptp(met, axis=-1)))
    return 0.9 * change(clear), 0.9 * change(proxy)


def exposed(q, area=AREA):
    return -np.expm1(-U * area / (CAP * q))


def store(air, q, area=AREA):
    # Full mean response of a mixed water body, from zero initial anomaly.
    a = U * area / CAP
    k = (q + a) * 86400 / (0.6 * area)
    decay = np.exp(-k)
    carry = -np.expm1(-k) / k
    current = np.zeros_like(q)
    out = []
    for v in air.T:
        target = v[:, None] * a / (q + a)
        out.append(target + (current - target) * carry)
        current = target + (current - target) * decay
    return np.concatenate(out, axis=1)


def source_curve(x):
    days = np.arange(len(x["start"]))
    y = x["history"][:, -1, 1]
    usable = np.isfinite(y)
    assert usable.sum() >= 70
    # Freeze a quadratic development curve. Continue to day 14 beyond
    # its final start only as an explicit extrapolation sensitivity.
    return np.polyfit((days[usable] - 48) / 48, y[usable], 2)


def features(x, curve):
    h = x["history"]
    daily = h[:, -1, 0:1]
    low = h[:, -1, 2:].sum(1, keepdims=True)
    supported = np.isfinite(low) & (low > 0)
    q = np.where(supported, low, FALLBACK)
    # Missing flows leave the held temperature unchanged for added heat.
    gain = np.where(supported, exposed(q), 0.0)
    air = change(x["air"].mean(-1))
    clear, solar = light(x["start"], x["air"])
    delta = solar / U
    ramp = 1 - np.exp(-LEAD / 3.0)
    upstream = h[:, -1, 1:2]
    source = np.nan_to_num(upstream - h[:, -4, 1:2]) * ramp
    riffle = np.nan_to_num(daily - h[:, -4, :1]) * ramp
    gap = h[:, :, 0] - h[:, :, 1]
    lag = np.nan_to_num(gap[:, -4:-3] - gap[:, -1:]) * ramp
    days = np.arange(len(daily))[:, None]
    seasonal = change(np.polyval(curve, (days + np.arange(15) - 48) / 48))
    full = (1 - gain) * source
    light_only = gain * delta
    a = air * gain
    out = {
        "energy": a,
        "constant": air * exposed(FALLBACK),
        "body": np.where(supported, store(air, q), 0.0),
        "source": a + full,
        "local": a + riffle,
        "lag": a + lag,
        "source_only": full,
        "curve": a + (1 - gain) * seasonal,
        "sun": a + light_only,
        "clear": a + gain * clear / U,
        "dark": a - light_only,
        "stored_sun": np.where(supported, store(air + delta, q), 0.0),
    }
    for label, area in (("small", AREA / 2), ("large", AREA * 2)):
        w = np.where(supported, exposed(q, area), 0.0)
        out[label] = w * air
        out[label + "_sun"] = w * (air + delta)
    # Predictors are changes in deg C, with no lead-dependent intercept.
    groups = {
        "weather": [air],
        "upstream": [air, source, seasonal, lag, riffle],
        "energy_fit": [a, light_only, gain * clear / U],
        "all_inputs": [
            air,
            source,
            seasonal,
            lag,
            riffle,
            a,
            light_only,
            gain * clear / U,
        ],
    }
    return out, {k: np.stack(v, axis=2) for k, v in groups.items()}, supported[:, 0]
