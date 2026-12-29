"""Forecast methods frozen without any of the seasonal thermometer targets."""

from dataclasses import dataclass

import numpy as np

from seasonal_inputs import A8, DAY, SITES, SL, N, alternatives, trial

BASE = "mixed_relax"
WEATHER = "fortnight24"
SIMPLE = ("last", "day", "mean", "cycle", "mixed")
MEMORY = ("persist", "week", "drift")
SPATIAL = ("same48", "exchange", "slow_shared", "fast_contrast")
ATMOS = (WEATHER, "first24", "pair", "short", "bent")
STRESSES = trial.STRESS


@dataclass(frozen=True)
class Prior:
    train: np.ndarray
    history: np.ndarray
    query: np.ndarray


def previous(x):
    return Prior(x.train.copy(), x.history.copy(), x.query.copy())


def slope(y):
    days = np.asarray(
        [
            np.nanmean(x) if np.isfinite(x).sum() >= 0.8 * DAY else np.nan
            for x in np.split(y, 14)
        ]
    )
    available = np.flatnonzero(np.isfinite(days))
    if len(available) < 7:
        return None
    values = [
        (days[j] - days[i]) / (j - i)
        for i in available
        for j in available
        if j - i >= 3
    ]
    if not values:
        return None
    return float(np.median(values))


def oscillations(v):
    x = trial.features(v.history, trial.COMBINED)
    beta = trial.fit(v.train, x)
    residual = v.train - x @ beta
    wave = trial.features(v.query, trial.COMBINED) @ beta
    initial = float(np.nanmean(residual[-DAY:]))
    return wave, initial, slope(residual)


def local(v):
    old = trial.harmonic(v.train, v.history, v.query)
    out = {k: old[k] for k in ("last", "day", "mean", "mixed", BASE)}
    values = v.train[-DAY:]
    out["cycle"] = np.tile(np.where(np.isfinite(values), values, out["day"][0]), 14)
    wave, initial, trend = oscillations(v)
    lead = np.clip(v.query, 0, 336)
    assert np.allclose(
        out[BASE], wave + initial * np.exp(-lead / 48), atol=1e-10, rtol=0.0
    )
    out["persist"] = wave + initial
    out["week"] = wave + initial * np.exp(-lead / 168)
    if trend is not None:
        out["drift"] = out["persist"] - 3 * trend * np.expm1(-lead / 72)
    return out


def weather(v, raw, out):
    # The earlier formulas are called unchanged on the seasonal input.
    frozen = trial.harmonic(v.train, v.history, v.query)
    air, _ = alternatives.atmospheric(v.train, v.history, v.query, raw, frozen)
    first, _ = trial.reservoirs(raw, v.train, v.history, v.query, out[BASE])
    out[WEATHER] = air[WEATHER]
    out["first24"] = first["h24_0.25"]
    initial = raw[:DAY].mean()
    short = alternatives.trailing(raw, DAY, initial)
    anomaly = short - initial

    def curve(tau, forcing):
        response = trial.response(forcing, tau)
        return np.interp(v.query, trial.QUARTER, response)

    out["short"] = out["persist"] + 0.25 * curve(24, anomaly)
    out["pair"] = out["persist"] + 0.125 * (curve(24, anomaly) + curve(120, anomaly))
    if "drift" in out:
        # Trailing-day mean refers to the preceding 24 h. Day 1 ends at 24 h,
        # day 14 at 336 h. Hold the line constant outside these endpoints.
        line = np.interp(trial.QUARTER[1:], [24.0, 336.0], [initial, raw[-DAY:].mean()])
        out["bent"] = out["drift"] + 0.25 * curve(24, short - line)


def spatial(inputs, out):
    if set(inputs) != set(SITES):
        return {"eligible": False, "reason": "missing partner"}
    a, b = inputs[SL], inputs[A8]
    common = np.isfinite(a.train) & np.isfinite(b.train)
    recent = common[-DAY:].sum()
    ok = common.sum() >= 0.8 * N and recent >= 0.8 * DAY and common[-4:].any()
    row = {"common": int(common.sum()), "last_day": int(recent), "eligible": bool(ok)}
    if not ok:
        return row
    # In the exact timestamp stresses, use actual common times only. An unmatched
    # station pair cannot be interpreted as a true simultaneous observation.
    if not np.allclose(a.history[common], b.history[common], atol=1.0e-10, rtol=0.0):
        return {**row, "eligible": False, "reason": "actual history clocks differ"}
    if not np.allclose(a.query, b.query, atol=1.0e-10, rtol=0.0):
        return {**row, "eligible": False, "reason": "actual target clocks differ"}
    rows = np.stack((a.train, b.train))
    rows[:, ~common] = np.nan
    mean = rows.mean(0)
    contrast = (rows[1] - rows[0]) * 0.5

    def decompose(series):
        return oscillations(Prior(series, a.history, a.query))[:2]

    m, x = decompose(mean)
    d, y = decompose(contrast)
    lead = np.clip(a.query, 0, 336)
    max_imbalance = 0.0
    for name, (common_h, contrast_h) in zip(
        SPATIAL, ((48, 48), (168, 12), (168, 48), (48, 12)), strict=True
    ):
        shared = m + x * np.exp(-lead / common_h)
        delta = d + y * np.exp(-lead / contrast_h)
        out[SL][name] = shared - delta
        out[A8][name] = shared + delta
        err = float(abs((out[SL][name] + out[A8][name]) / 2 - shared).max())
        max_imbalance = max(err, max_imbalance)
        assert err < 1.0e-9
    for site, z in zip(SITES, rows, strict=True):
        original = trial.harmonic(z, a.history, a.query)[BASE]
        row[site + "_error"] = float(abs(original - out[site]["same48"]).max())
        assert row[site + "_error"] <= 1.0e-6
    row["mean_error"] = max_imbalance
    return row


def predict(inputs, source, stress):
    out = {}
    for site, v in inputs.items():
        rows = out[site] = local(v)
        if source["supported"]:
            raw = trial.air(source, site, stress)
            weather(v, raw, rows)
    diagnostics = spatial(inputs, out)
    for group in out.values():
        assert all(v.shape == (N,) and np.isfinite(v).all() for v in group.values())
    return out, diagnostics
