"""Forecast-only branch routing with explicit return flow and heat budgets."""

from __future__ import annotations

import numpy as np

MODES = ("low", "split", "return")
THERMAL = ("held", "relax", "air04", "air10", "estimate", "depart")
ROUTES = ("full", "half", "uptake")
STORE = (1.0, 0.5)


def invert(temperature, lowtemp, low, ret):
    # No negative branch or division by a nearly absent return.
    share = np.divide(ret, ret + low, out=np.zeros_like(ret), where=(ret + low) > 0)
    safe = (share >= 0.2) & (low >= 0) & (ret > 0)
    v = temperature + np.divide(
        (temperature - lowtemp) * low, ret, out=np.zeros_like(ret), where=safe
    )
    return np.where(safe & (v >= 0.5) & (v <= 35), v, np.nan)


def divide(total, q, r, mode):
    if mode == "low":
        a = np.minimum(total, q)
    elif mode == "return":
        a = np.maximum(0, total - r)
    elif mode == "split":
        a = np.divide(
            total * q, q + r, out=np.full_like(total, np.nan), where=(q + r) > 0
        )
    else:
        raise ValueError(mode)
    b = total - a
    ok = (total > 0) & (q >= 0) & (r >= 0)
    return np.where(ok, a, np.nan), np.where(ok, b, np.nan)


def mix(x, y, q, r):
    return np.divide(
        x * q + y * r, q + r, out=np.full_like(q, np.nan), where=(q + r) > 0
    )


def evolve(temp, inlet, equilibrium, turnover, loss):
    # Exact one-day step of the stirred volume with two first-order terms.
    target = (turnover * inlet + loss * equilibrium) / (turnover + loss)
    return temp + (-np.expm1(-(turnover + loss))) * (target - temp)


def model(f, mode, heat, volume=1.0, sensor="ORF25"):
    q = f["TFB20"] + f["ORF20"]
    r = f["TAB272"]
    inlet = f[sensor]
    water = np.where(f["TAB15"] > 0, f["TAB15"] * volume, np.nan)
    start = invert(f["FTA"], f["FRA"], q, r)
    ok = (water > 0) & np.isfinite(start + inlet)
    start = np.where(ok, start, np.nan)
    a, b = divide(f["total"], q[:, None], r[:, None], mode)
    air = f["air"]
    diff = air[:, 0] - start
    turnover = 86400 * r / water
    if heat in ("air04", "air10"):
        loss = 1.0 / int(heat[-2:])
    elif heat == "estimate":
        # Infer exchange from the initial heat balance only when the
        # numerator and denominator suggest positive atmospheric heating.
        valid = (diff > 0.5) & (start > inlet)
        gain = np.divide(
            turnover * (start - inlet), diff, out=np.full_like(q, 0.2), where=valid
        )
        loss = np.clip(gain, 0.05, 0.5)
    elif heat == "depart":
        loss = 0.2
    temp = start.copy()
    path = []
    for d in range(14):
        if heat == "held":
            temp = start
        elif heat == "relax":
            dst = start + 0.5 * (air[:, d + 1] - air[:, 0])
            temp = temp + (-np.expm1(-1.0 / 3)) * (dst - temp)
        else:
            eq = air[:, d + 1]
            if heat == "depart":
                # Adjust effective equilibrium so unchanged throughput and
                # weather leave the initial heat store exactly stationary.
                eq = start + turnover * (start - inlet) / loss + (eq - air[:, 0])
            temp = evolve(temp, inlet, eq, 86400 * b[:, d] / water, loss)
        path.append(temp)
    outlet = mix(f["riffle"], np.stack(path, axis=1), a, b)
    mask = np.isfinite(outlet) & (outlet >= 0.5) & (outlet <= 35)
    base = f["branch"][:, 0]
    mask &= np.isfinite(base)
    return np.where(mask, outlet - base, 0.0), mask


def catalog():
    for mode in MODES:
        for heat in THERMAL:
            for v in STORE[:1] if heat in ("held", "relax") else STORE:
                yield mode + "_" + heat + ("_half" if v < 1 else ""), (mode, heat, v)


def route(f, delta, method):
    previous = np.pad(delta[:, :-1], ((0, 0), (1, 0)))
    dst = f["branch"].copy()
    for k in range(3):
        if k == 0 or method == "full":
            increment = delta
        elif method == "half":
            increment = delta * 0.5
        elif method == "uptake":
            weight = k * 0.25
            increment = (delta + weight * (previous - delta)) * np.exp(-weight)
        else:
            raise ValueError(method)
        dst[:, k] += increment
    return dst
