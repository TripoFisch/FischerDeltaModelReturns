"""Piecewise-constant surface flux and a finite or external water reservoir."""

from datetime import datetime, timedelta

import numpy as np
from scipy.signal import lfilter

from stations import donor

trial = donor.trial
HOURS = trial.QUARTER
MID = HOURS[:-1] + 0.125
STEP = 0.25
N = len(MID)
CAPACITY = 4.18e6
G = 30.0
RATE = 1.0 / 72.0
RATIO = 5.0
BUDGET = (
    "slab",
    "slower",
    "fast",
    "neutral",
    "dim",
    "clear",
    "strong_loss",
    "low_loss",
    "two_depth",
)
EXCHANGE = ("renew", "start", "slow", "pulsed", "blend", "finite")
CONTROLS = (
    "last",
    "day",
    "mean",
    "mixed",
    "mixed_relax",
    "week",
    "fortnight24",
    "short",
    "pair",
    "first24",
)
ALL = CONTROLS + BUDGET + EXCHANGE


def light(date, latitude):
    a = datetime.strptime(date, "%Y%m%d%H")
    jd = np.array([(a + timedelta(days=j)).timetuple().tm_yday for j in range(14)])
    phi = np.radians(latitude)
    phase = 2 * np.pi * jd / 365.0
    ratio = 1 + 0.033 * np.cos(phase)
    dec = 0.409 * np.sin(phase - 1.39)
    sunset = np.arccos(-np.tan(phi) * np.tan(dec))
    integral = sunset * np.sin(phi) * np.sin(dec) + np.cos(phi) * np.cos(dec) * np.sin(
        sunset
    )
    # FAO solar constant in MJ / m² / minute. Convert to daily mean W / m².
    return 0.0820 * 1.0e6 / 60 / np.pi * ratio * integral


def times(query, n, step):
    p = query / step
    ix = np.clip(np.floor(p).astype(int), 0, n - 1)
    delta = query - ix * step
    assert delta.min() >= -1.0e-10 and delta.max() <= step + 1.0e-10
    return ix, delta


def single(initial, equilibrium, k, query, ext=0.0, rate=0.0, step=STEP):
    lam = k + np.broadcast_to(rate, equilibrium.shape)
    outer = np.broadcast_to(ext, equilibrium.shape)
    forcing = k * equilibrium + rate * outer
    target = np.divide(forcing, lam, out=np.zeros_like(lam), where=lam > 0)
    remain = np.exp(-lam * step)
    if float(np.ptp(lam)) < 1.0e-15:
        w = remain[0]
        new = lfilter([1.0 - w], [1.0, -w], target, zi=[initial * w])[0]
    else:
        new = np.zeros_like(target)
        current = initial
        for j, weight in enumerate(remain):
            current = current * weight + (1.0 - weight) * target[j]
            new[j] = current
    start = np.r_[initial, new[:-1]]
    # Integrate atmospheric and advective power separately over each step.
    kernel = np.divide(
        -np.expm1(-lam * step), lam, out=np.full_like(lam, step), where=lam > 0
    )
    time_average = target * step + (start - target) * kernel
    heat = k * (equilibrium * step - time_average)
    water = rate * (step * outer - time_average)
    residual = np.cumsum(heat + water) - (new - initial)
    assert abs(residual).max() < 1.0e-9
    ix, t = times(query, len(equilibrium), step)
    temp = target[ix] + (start[ix] - target[ix]) * np.exp(-lam[ix] * t)
    budget = {
        "air_C": float(heat.sum()),
        "water_C": float(water.sum()),
        "change_C": float(new[-1] - initial),
        "max_error_C": float(abs(residual).max()),
    }
    return temp, budget


def finite(initial, equilibrium, k, query, outer, rate=RATE, step=STEP):
    # Scale the reservoir temperature by sqrt(volume ratio) to obtain a symmetric
    # two-state operator. Each eigencomponent has an exact exponential update.
    root = np.sqrt(RATIO)
    mat = np.array([[k + rate, -rate / root], [-rate / root, rate / RATIO]])
    eigen, vec = np.linalg.eigh(mat)
    eigen = np.maximum(0.0, eigen)
    start = np.array([initial, root * outer]) @ vec
    target = equilibrium[:, None] * (np.array([1.0, root]) @ vec)
    weight = np.exp(-step * eigen)
    each = []
    for j, w in enumerate(weight):
        output = lfilter([1.0 - w], [1.0, -w], target[:, j], zi=[w * start[j]])[0]
        each.append(output)
    values = np.stack(each, axis=1)
    previous = np.vstack((start, values[:-1]))
    # The external reservoir receives no atmospheric heat. Flux exchanged with
    # the slab must be equal and opposite in their capacity-weighted sum.
    kernel = np.divide(
        -np.expm1(-eigen * step), eigen, out=np.full_like(eigen, step), where=eigen > 0
    )
    average = (target * step + (previous - target) * kernel) @ vec.T
    integrated = average / np.array([1.0, root])
    heat = k * (equilibrium * step - integrated[:, 0])
    water = rate * (integrated[:, 1] - integrated[:, 0])
    u = values @ vec.T / np.array([1.0, root])
    da = u[:, 0] - initial
    db = RATIO * (u[:, 1] - outer)
    error = np.column_stack(
        (da + db - np.cumsum(heat), da - np.cumsum(heat + water), db + np.cumsum(water))
    )
    residual = float(abs(error).max())
    assert residual < 1.0e-8
    ix, t = times(query, len(equilibrium), step)
    state = target[ix] + (previous[ix] - target[ix]) * np.exp(-t[:, None] * eigen)
    temp = state @ vec[0]
    return temp, {
        "air_C": float(heat.sum()),
        "water_C": float(water.sum()),
        "change_C": float(da[-1]),
        "companion_change_C": float(db[-1] / RATIO),
        "max_error_C": residual,
    }


def diagnostics():
    query = np.arange(0.0, 336.1, 0.1)
    n = 1344
    k = 3600 * G / (2 * CAPACITY)
    example = 15.0 + np.sin(np.arange(n) / 110)
    fixed = np.full(n, 13.0)
    errors = {}

    def compare(label, a, b):
        err = float(np.max(abs(a - b)))
        assert err < 1.0e-8
        errors[label] = err

    compare("fixed", single(13.0, fixed, k, query, 13.0, RATE)[0], 13.0)
    compare("isolation", single(17.0, example, 0.0, query, 9.0, 0.0)[0], 17.0)
    compare(
        "displacement",
        single(17.0, example, 0.0, query, 9.0, RATE)[0],
        9.0 + 8.0 * np.exp(-RATE * query),
    )
    compare("fresh", single(17.0, fixed, k, query)[0], 13.0 + 4.0 * np.exp(-k * query))
    compare(
        "closed",
        finite(17.0, fixed, 0.0, query, 9.0)[0],
        (17.0 + 9.0 * RATIO) / (1.0 + RATIO)
        + 8 * RATIO / (1.0 + RATIO) * np.exp(-(1 + 1 / RATIO) * RATE * query),
    )
    compare(
        "open",
        finite(17.0, example, k, query, 9.0, 0.0)[0],
        single(17.0, example, k, query)[0],
    )
    for fn in (single, finite):
        a, d = fn(17.0, example, k, query, 9.0, RATE)
        b, e = fn(17.0, np.repeat(example, 2), k, query, 9.0, RATE, 0.125)
        compare(fn.__name__ + "_refine", a, b)
        errors[fn.__name__ + "_balance"] = max(d["max_error_C"], e["max_error_C"])
    return errors


def predict(date, lat, train, hist, query, source, site, stress, day):
    # No field value at launch or later is passed here.
    assert min(query) >= 0 and max(query) < 336.0 and max(hist) < 0
    x = trial.features(hist, trial.COMBINED)
    beta = trial.fit(train, x)
    base = trial.features(query, trial.COMBINED) @ beta
    residual = train - x @ beta
    offset = np.nanmean(residual[-day:])
    initial = beta[0] + offset
    raw = trial.air(source, site, stress)
    daily = raw.reshape(14, 96).mean(1)
    radiation = light(date, lat)
    starting = daily[0]
    short = donor.alternatives.trailing(raw, 96, starting)
    diff = short - starting

    def res(v, h):
        return np.interp(query, HOURS, trial.response(v, h))

    def constant(v):
        return np.full_like(query, v)

    a = res(diff, 24.0)
    persist = base + offset
    local = base + offset * np.exp(-query / 48.0)
    out = {
        "last": constant(train[np.isfinite(train)][-1]),
        "day": constant(np.nanmean(train[-day:])),
        "mean": constant(np.nanmean(train)),
        "mixed": base,
        "mixed_relax": local,
        "week": base + offset * np.exp(-query / 168.0),
        "short": persist + 0.25 * a,
        "pair": persist + 0.125 * (a + res(diff, 120.0)),
        "first24": local + 0.25 * a,
        "fortnight24": local + 0.25 * res(short - raw.mean(), 24.0),
    }
    extra = {}
    k = 3600 * G / (2.0 * CAPACITY)
    anomaly = base - beta[0]

    def ambient(frac=0.5, other=100.0):
        return np.repeat(daily + (frac * radiation - other) / G, 96)

    def add(key, value):
        curve, book = value
        out[key] = curve + anomaly
        extra[key] = book

    for key, depth, fraction, loss in (
        ("slab", 2.0, 0.5, 100.0),
        ("slower", 6.0, 0.5, 100.0),
        ("fast", 1.0, 0.5, 100.0),
        ("neutral", 2.0, 0.0, 0.0),
        ("dim", 2.0, 0.4, 100.0),
        ("clear", 2.0, 0.6, 100.0),
        ("strong_loss", 2.0, 0.5, 125.0),
        ("low_loss", 2.0, 0.5, 75.0),
    ):
        add(key, single(initial, ambient(fraction, loss), 2.0 * k / depth, query))
    out["two_depth"] = 0.5 * (out["slab"] + out["slower"])
    out["blend"] = 0.5 * (out["slab"] + local)
    tide = np.r_[0.0, beta[3:5], beta[7:9]]
    derivative = abs(trial.features(MID, trial.TIDE, derivative=True) @ tide)
    pulse = (
        0.5 + 0.5 * derivative / derivative.mean()
        if derivative.mean() > 1.0e-12
        else 1.0
    )
    slow = beta[0] + offset * np.exp(-MID / 168.0)
    for key, temp, rate in (
        ("renew", beta[0], RATE),
        ("start", initial, RATE),
        ("slow", slow, RATE),
        ("pulsed", beta[0], RATE * pulse),
    ):
        add(key, single(initial, ambient(), k, query, temp, rate))
    add("finite", finite(initial, ambient(), k, query, beta[0]))
    assert set(out) == set(ALL)
    assert all(v.shape == query.shape and np.isfinite(v).all() for v in out.values())
    return out, {
        "budget": extra,
        "initial": float(initial),
        "background": float(beta[0]),
        "daily_air_C": daily.tolist(),
        "radiation_W_m2": radiation.tolist(),
        "mean_rate_times_72h": float(np.mean(pulse)),
    }
