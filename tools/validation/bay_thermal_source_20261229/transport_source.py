"""Alternatives built on changes and upstream thermal state."""

import numpy as np

from dynamic_source import flow, weather
from fit_source import POWERS, contact, mass
from forcing_source import DISCHARGE, FEATHER, NAMES, RANGE, SAC, normal, training

WEIGHTS = ("quadratic", "gaussian", "finite")
DIFFERENCE = ("change", "propagate", "stationary")
GRADIENT = ("plain", "square", "full")
COUPLED = ("progress", "season", "reserve")
OPERATORS = ("operator", "calendar", "incline")
TEMP2 = (*DIFFERENCE, *GRADIENT, *WEIGHTS, *COUPLED)
FLOW2 = (*WEIGHTS, *OPERATORS)


def learn(fitted, clock):
    t, daily, met = training(clock)
    air = met.mean(-1)
    weather_change = np.diff(air, axis=1)
    growth = np.diff(daily, axis=1)
    heating = {}
    for chain, flow_index in ((SAC, 8), (FEATHER, 10)):
        src = chain[0]
        inlet = daily[..., src]
        q = daily[..., flow_index]
        for position, j in enumerate(chain):
            history = growth[:, :-1, j]
            target = growth[:, 1:, j]
            result = heating[NAMES[j]] = {}
            result["local"] = mass(target, history, weather_change[:, 1:])
            if not position:
                continue
            upstream = chain[position - 1]
            result["chain"] = mass(
                target, history, weather_change[:, 1:], growth[:, 1:, upstream]
            )
            for name, power in POWERS.items():
                coeff = contact(q, np.nanmedian(q), power)
                scaled = np.diff(coeff * (air - inlet), axis=1)
                effect = np.diff(daily[..., j] - inlet, axis=1)
                result[name] = mass(effect, scaled)[0]
    delta = daily - normal(t) @ np.asarray(fitted["annual"]).T
    spread = np.nanmean(delta**2, axis=(0, 1)) ** 0.5
    assert np.all(spread > 0)
    return {"heating": heating, "scale": spread.tolist()}


def changes(x, p, extra, mode):
    _raw, low = weather(p)
    air = np.concatenate([p["air"][:, :1], low + p["normal_air"][:, 1:]], axis=1)
    change = np.diff(air, axis=1)
    state = p["water"][:, :8]
    init = x["history"][:, :8, -2]
    dynamic = np.zeros((*state.shape, 15))
    dynamic[:, :, 0] = np.nan_to_num(state - init)
    for chain in (SAC, FEATHER):
        for k, j in enumerate(chain):
            f = extra["heating"][NAMES[j]]
            if k == 0 and mode == "stationary":
                continue
            a, b = f["local"]
            for d in range(14):
                step = dynamic[:, j, d]
                change_air = change[:, d]
                proposal = a * step + b * change_air
                if k and mode != "change":
                    parent = chain[k - 1]
                    l0, l1, l2 = f["chain"]
                    carried = (
                        l0 * step + l1 * change_air + l2 * dynamic[:, parent, d + 1]
                    )
                    proposal = np.where(p["ready"][:, parent], carried, proposal)
                dynamic[:, j, d + 1] = proposal
    return state[:, :, None] + np.cumsum(dynamic[:, :, 1:], axis=-1)


def transfer(p, fit, extra, upstream, power="root"):
    """Apply the observed path warming plus modeled change in air contrast."""
    air = weather(p)[1] + p["normal_air"][:, 1:]
    ans = upstream[:, :8].copy()
    for area, flow_index in ((SAC, 8), (FEATHER, 10)):
        origin = area[0]
        before = p["air"][:, :1] - p["water"][:, [origin]]
        delta = air - upstream[:, origin] - before
        q = p["water"][:, flow_index]
        ready = p["ready"][:, origin] & p["ready"][:, flow_index] & (q > 0)
        for j in area[1:]:
            k = extra["heating"][NAMES[j]][power]
            ref = fit["thermal"][NAMES[j]][power][0]
            ratio = contact(q, ref, POWERS[power])
            offset = p["water"][:, [j]] - p["water"][:, [origin]]
            effect = np.minimum(1, k * ratio)
            advected = upstream[:, origin] + offset + effect[:, None] * delta
            ans[:, j] = np.where(ready[:, None], advected, ans[:, j])
    return ans


def route(x, p, fit, proposal):
    ans = proposal[:, 8:].copy()
    h = x["history"]
    for src, dst in DISCHARGE:
        coeff = fit["routing"][NAMES[dst]]
        w = coeff["fraction"]
        pair = np.concatenate(
            [h[:, src, -2:], np.maximum(0.0, proposal[:, src])], axis=1
        )
        base = (
            w * pair[:, :-1]
            + (1 - w) * pair[:, 1:]
            + p["calendar"][:, 1:] @ coeff["curve"]
        )
        update = (
            base[:, 1:] + (p["water"][:, [dst]] - base[:, :1]) * coeff["lag"] ** RANGE
        )
        valid = p["ready"][:, src] & np.isfinite(h[:, src, -2])
        ans[:, dst - 8] = np.where(valid[:, None], update, p["seasonal"][:, dst])
    return ans


def combine(x, p, fit, extra, clock):
    curves = p["curve"]
    base = p["seasonal"]
    hold = np.broadcast_to(p["water"][:, :, None], base.shape)
    scaled = ((p["water"] - curves[:, :, 1]) / extra["scale"]) ** 2
    out = {}
    for k in DIFFERENCE:
        trial = base.copy()
        trial[:, :8] = changes(x, p, extra, k)
        out[k] = trial
    for k, power in zip(GRADIENT, POWERS, strict=True):
        trial = base.copy()
        trial[:, :8] = transfer(p, fit, extra, hold, power)
        out[k] = trial
    weights = (1 / (1 + scaled), np.exp(-0.5 * scaled), np.maximum(0.0, 1 - scaled))
    for k, t, w in zip(WEIGHTS, COUPLED, weights, strict=True):
        off = hold + w[:, :, None] * (base - hold)
        out[k] = off
        trial = base.copy()
        trial[:, :8] = transfer(p, fit, extra, off)
        out[t] = trial
    old = dict(flow(x, p, fit, clock))
    for k, v in zip(
        OPERATORS, (base[:, 8:], old["common"], old["median"]), strict=True
    ):
        trial = base.copy()
        trial[:, 8:] = 0.5 * (v + x["raw"][:, 8:, None])
        trial[:, 8:] = route(x, p, fit, trial)
        out[k] = trial
    return out
