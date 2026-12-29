"""Issue-only release, branch and weather alternatives. No future gauge arguments."""

from functools import lru_cache

import numpy as np
from dynamic_source import forecast
from fit_source import contact
from forcing_source import NAMES

from prepare_spawn import DAY, LEAD, curve
from spawn_inputs import THERMAL, read

CONTROLS = ("hold", "mean", "seasonal", "prior")
RIFFLE = ("air_departure", "recurrent", "relax")
POLICY = ("weekly", "servo", "integral")
MIX = ("contrast", "climate", "minimum", "twice_minimum")
COMB = ("season_blend", "branch_blend", "variable_blend")
WEATHER = ("air_level", "air_shift", "air_half", "air_reach")


@lru_cache
def coefficients(clock):
    name = "civil" if clock == "civil" else "main"
    return read("source-fits", THERMAL)[name], read("riffle-fits")[name]


def average(z):
    n = np.isfinite(z).sum(-1)
    return np.nansum(z, axis=-1) / np.maximum(n, 1)


def safe(value, alternative):
    return np.where(np.isfinite(value), value, alternative)


def low(x, fit, air):
    """A release estimate, a seasonal reference and three air alternatives."""
    t = x["time"]
    b = curve(t[:, None] + DAY * np.arange(-13, 15))
    climate = b @ fit["calendar_water"]
    normal = climate[:, 13:]
    past = x["riffle"]
    start = past[:, -1:]
    ok = np.isfinite(x["latest"][:, None]) & np.isfinite(start)
    departure = start - normal[:, :1]
    seasonal = normal[:, 1:] + departure * fit["lag"] ** LEAD
    recent = past - climate[:, :14]
    rate = 14 * average(np.diff(past, axis=-1) ** 2)
    dist = average(recent) ** 2
    p = np.divide(rate, rate + dist, out=np.zeros_like(rate), where=(rate + dist) > 0)
    p[np.isfinite(past).sum(-1) < 10] = 0
    prior = start + p[:, None] * (seasonal - start)
    memory, sensitivity = fit["daily_response"]
    z = np.empty_like(air)
    z[:, 0] = departure[:, 0]
    anomaly = air - b[:, 13:] @ fit["calendar_air"]
    for d in range(14):
        z[:, d + 1] = memory * z[:, d] + sensitivity * anomaly[:, d + 1]
    rec = normal[:, 1:] + z[:, 1:]
    instant = (
        normal[:, 1:] + departure + sensitivity * (anomaly[:, 1:] - anomaly[:, :1])
    )
    decay = np.exp(-LEAD / 7)
    estimates = {
        "hold": x["latest"][:, None],
        "mean": start,
        "seasonal": seasonal,
        "prior": prior,
        "air_departure": instant,
        "recurrent": rec,
        "relax": (1 - decay) * rec + decay * instant,
    }
    return {
        k: np.where(ok, np.broadcast_to(v, seasonal.shape), np.nan)
        for k, v in estimates.items()
    }


def attenuate(x, fit, j, flow):
    key = NAMES[j]
    ref = fit["thermal"][key]["root"][0]
    k = fit["extra"]["heating"][key]["root"]
    q = x["history"][:, flow, -1]
    ready = np.isfinite(x["raw"][:, flow]) & (q > 0)
    return np.minimum(1, k * contact(np.where(ready, q, ref), ref, 0.5))[:, None]


def downstream(x, fit, base, index, change, delay=True):
    """Allow a fraction of the release adjustment to arrive the following day."""
    origin, stops, flow = (0, [1, 2, 3, 4], 8) if index == 0 else (5, [6, 7], 10)
    now = np.where(np.isfinite(base[:, [origin], 0]), safe(change, 0.0), 0.0)
    v = base.copy()
    v[:, origin] += now
    previous = np.pad(now[:, :-1], ((0, 0), (1, 0)))
    for position, j in enumerate(stops, 1):
        fraction = position / len(stops) if delay else 0.0
        delta = now + fraction * (previous - now)
        v[:, j] += (1 - attenuate(x, fit, j, flow)) * delta
    return v


def policy(x, fit, base):
    aim = (53.5 - 32) * 5 / 9
    e = aim - base[:, 1]
    yield "weekly", downstream(x, fit, base, 0, e * (1 - np.exp(-LEAD / 7)))
    window = x["history"][:, 1, -7:]
    gap = aim - average(window)
    confidence = 1 / (1 + gap**2)
    confidence[np.isfinite(window).sum(-1) < 5] = 0
    for name in ("servo", "integral"):
        correction = np.zeros_like(e)
        previous = np.zeros(len(e))
        for d in range(14):
            residual = e[:, d] - previous
            proposal = residual / 3
            if name == "integral":
                proposal = confidence * (proposal + gap * np.exp(-d / 3) / 6)
            previous = np.clip(previous + np.clip(proposal, -0.3, 0.3), -1.2, 1.2)
            correction[:, d] = previous
        yield name, downstream(x, fit, base, 0, correction)


def branch(x, fit, lowfit, base, flow, projected):
    a = x["history"][:, 5, -1:]
    h = x["riffle"][:, -1:]
    gap = a - h

    def move(contrast):
        return downstream(x, fit, base, 5, projected + contrast - base[:, 5])

    yield "contrast", move(gap)
    seasonal = (
        curve(x["time"][:, None] + DAY * np.arange(15)) @ lowfit["calendar_contrast"]
    )
    yield "climate", move(seasonal[:, 1:] + (gap - seasonal[:, :1]) * np.exp(-LEAD / 7))
    q0 = x["history"][:, 10, -1:]
    q = flow[:, 2]
    for name, cfs in (("minimum", 600), ("twice_minimum", 1200)):
        lowflow = cfs * 0.028316846592
        warm = np.maximum(0, 1 - lowflow / np.maximum(q0, 1e-3))
        weight = np.maximum(0, 1 - lowflow / np.maximum(q, 1e-3))
        # The initial inferred warm contrast is defined only where at least a
        # fifth of discharge would be carried by the hypothetical warm branch.
        change = weight * gap / np.maximum(warm, 0.2)
        yield name, move(np.where(warm >= 0.2, change, np.nan))


def combine(x, base, seasonal, newer):
    yield "season_blend", 0.5 * (seasonal + base)
    yield "branch_blend", 0.5 * (newer + base)
    history = average(x["hourly"][:, :, -7:])
    thermal = average(np.diff(history, axis=-1) ** 2) * 7
    dist = (history[:, :, -1] - seasonal[:, :, 0]) ** 2
    weight = np.divide(
        thermal, thermal + dist, out=np.zeros_like(thermal), where=(thermal + dist) > 0
    )
    yield "variable_blend", newer + weight[:, :, None] * (seasonal - newer)


def spatial(x, fit, base, m):
    regional = x["met"].mean(-1)[:, None, :]
    local = x["regional"].mean(-1)
    support = x["spatial"][:, None, None]
    if m == "air_reach":
        source = local[:, [0, 0, 0, 0, 0, 5, 5, 5, 8]]
        local = 0.5 * (local + source)
    diff = np.where(support, local - regional, 0)
    if m == "air_half":
        diff *= 0.5
    if m != "air_level":
        diff -= diff[:, :, :1]
    # Old model uses the change in air contrast from issue. A uniform local
    # offset cancels exactly. The low-flow recurrent response is level-aware.
    shift = diff[:, :, 1:].copy()
    shift[:, :, 5:] = (diff[:, :, 4:-2] + diff[:, :, 5:-1] + diff[:, :, 6:]) / 3
    shift -= diff[:, :, :1]
    new = base.copy()
    for j in (1, 2, 3, 4, 6, 7):
        q = 8 if j < 5 else 10
        origin = 0 if j < 5 else 5
        new[:, j] += np.where(
            np.isfinite(base[:, [origin], 0]),
            attenuate(x, fit, j, q) * shift[:, j],
            0.0,
        )
    return new, regional[:, 0] + diff[:, 8]


def predict(x, variant, choose=None, active=False):
    fit, lowfit = coefficients(variant)
    clock = variant if variant in ("civil", "embargo") else "main"
    previous = forecast(x, fit, clock)
    A = low(x, lowfit, x["met"].mean(-1))
    temp = {}
    flow = {}
    for k in CONTROLS:
        candidate = previous[k if k != "prior" else "fortnight"]
        temp[k] = np.concatenate([candidate[:, :8], A[k][:, None]], axis=1)
        flow[k] = previous[k if k != "prior" else "local_average"][:, 8:]
    base = temp["prior"]
    for k in RIFFLE:
        value = base.copy()
        value[:, 8] = A[k]
        temp[k] = value
    temp.update(policy(x, fit, base))
    if choose:
        riffle = choose["riffle"]
        temp.update(branch(x, fit, lowfit, base, flow["prior"], A[riffle]))
        temp["process"] = base.copy()
        temp["process"][:, :5] = temp[choose["policy"]][:, :5]
        temp["process"][:, 5:8] = temp[choose["mixing"]][:, 5:8]
        temp["process"][:, 8] = A[riffle]
        temp.update(combine(x, base, temp["seasonal"], temp["process"]))
        if active:
            for m in WEATHER:
                v, air = spatial(x, fit, base, m)
                temp[m] = v.copy()
                newlow = low(x, lowfit, air)[riffle]
                temp[m][:, 8] += newlow - A[riffle]
                combined = v.copy()
                combined[:, :5] = dict(policy(x, fit, v))[choose["policy"]][:, :5]
                mixed = dict(branch(x, fit, lowfit, v, flow["prior"], newlow))
                combined[:, 5:8] = mixed[choose["mixing"]][:, 5:8]
                combined[:, 8] = newlow
                temp["process_" + m] = combined
    for k, v in temp.items():
        assert np.array_equal(np.isfinite(v), np.isfinite(base)), k
        temp[k] = np.clip(v, 0.5, 35)
    for k, v in flow.items():
        assert np.array_equal(np.isfinite(v), np.isfinite(flow["prior"])), k
    return temp, flow
