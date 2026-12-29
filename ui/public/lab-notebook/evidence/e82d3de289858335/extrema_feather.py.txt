"""Estimate heating and cooling excursions while preserving the predicted daily mean."""

import numpy as np
from forcing_source import training

from feather_data import average, panel
from feather_inputs import read
from fit_feather import regress
from flow_feather import assert_mean, coefficients, cycles

MOMENTS = ("min", "max")
TIMES = ("repeat_cycle", "harmonic", "air", "brief", "long")
TAUS = {"air": 0.0, "brief": 1.0, "long": 3.0}


def feature(air, q, scale, days):
    phase = air[:, :, 1]
    span = np.ptp(air, axis=-1)
    shift = phase - air[:, :, 2]
    filtered = shift.copy()
    if days > 0:
        a = np.exp(-1 / days)
        for i in range(1, air.shape[1]):
            filtered[:, i] = a * filtered[:, i - 1] + (1 - a) * shift[:, i]
    ratio = np.sqrt(scale / np.maximum(q, 1))
    return np.stack([np.ones_like(span), phase, span, ratio, filtered], axis=-1)


def fit(mode):
    cal = coefficients(mode)
    times, _, raw = training(mode)
    v = []
    for n, y in enumerate((2021, 2022)):
        d, u, _, _, _ = panel(y, mode == "civil")
        assert np.array_equal(d, times[n, : len(d)])
        v.append(u)
    w = np.stack(v)
    obs = w[:, :, :4]
    mean = obs.mean(-1)
    z = (mean - obs.min(-1), obs.max(-1) - mean)
    out = {}
    for key, tau in TAUS.items():
        form = feature(raw[:, : len(d)], average(w[:, :, 4]), cal["average_q"], tau)
        coefs = []
        for target in z:
            model = []
            for i in range(4):
                r = form.copy()
                if i == 3:
                    r[:, :, -2] = 0.0
                model.append(regress(r, target[:, :, i], 0.1).tolist())
            coefs.append(model)
        out[key] = coefs
    return out


def reshape(cycle, lower, upper):
    # Transfer a local phase pattern onto asymmetric excursions. Solve a
    # monotone exponent so the daily mean still equals the model estimate.
    span = np.ptp(cycle, axis=-1, keepdims=True)
    z = (cycle - cycle.min(-1, keepdims=True)) / np.maximum(1e-9, span)
    target = lower / (lower + upper)
    lo, hi = np.full_like(target, 0.05), np.full_like(target, 24.0)
    for _ in range(24):
        mid = (lo + hi) * 0.5
        less = np.mean(z ** mid[..., None], -1) > target
        lo = np.where(less, mid, lo)
        hi = np.where(less, hi, mid)
    wave = (z ** mid[..., None] - target[..., None]) * (lower + upper)[..., None]
    wave = np.where((span > 0.1) & np.isfinite(wave), wave, cycle)
    return wave - wave.mean(-1, keepdims=True)


def predict_extremes(x, mode, q):
    fit0 = coefficients(mode)
    cycle = cycles(x, fit0)
    v = q[..., None]
    out = {"repeat_cycle": v + cycle["yesterday"], "harmonic": v + cycle["fitted"]}
    ref = read("extreme-fit")["civil" if mode == "civil" else "main"]
    flow = x["days"][:, -1, 4]
    flow = np.where(np.isfinite(flow), flow, fit0["average_q"])
    for key, tau in TAUS.items():
        features = feature(
            x["met"],
            np.broadcast_to(flow[:, None], x["met"].shape[:2]),
            fit0["average_q"],
            tau,
        )
        coeff = np.asarray(ref[key])
        limits = np.einsum("ijk,abk->aijb", features[:, 1:], coeff).clip(0.05, 5.0)
        lower, upper = limits
        out[key] = v + reshape(cycle["harmonic"], lower, upper)
    for p in out.values():
        assert_mean(p, q)
    return out
