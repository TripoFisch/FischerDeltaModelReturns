"""Estimate phase differences on common valid instants without moving a clock."""
from __future__ import annotations

import numpy as np

# NOAA CO-OPS speeds, deg per mean solar hour. No San Francisco phases or
# amplitudes are imported. Time begins at the forecast origin in each fit.
SPEED = dict(M2=28.9841042, S2=30., K1=15.0410686, O1=13.9430356)
FREQUENCY = np.deg2rad(SPEED["M2"])
PERIOD_MINUTES = 60 * 2 * np.pi / FREQUENCY


def wrap(minutes):
    return float((minutes + PERIOD_MINUTES/2) % PERIOD_MINUTES - PERIOD_MINUTES/2)


def support(ids, total):
    # Quarter hour 1 belongs to elapsed hour 1, as does quarter hour 4.
    return dict(n=len(ids), hours=len(np.unique(ids // 4)), expected=total // 4,
                qualified=bool(len(ids) >= 24 and len(np.unique(ids // 4)) >= .8 * (total // 4)))


def fit(ids, methods, threshold, single=False):
    """All columns use the very same missing-value mask and design."""
    hours = (ids + 1) / 4.
    if len(hours) < 24 or np.ptp(hours) < 48:
        return dict(status="too short")
    design = [np.ones(len(hours)), (hours - np.mean(hours)) / np.ptp(hours)]
    for degrees in list(SPEED.values())[:1 if single else 4]:
        angle = np.deg2rad(degrees) * hours
        design.extend((np.cos(angle), np.sin(angle)))
    design = np.column_stack(design)
    b = np.column_stack([y[ids] for y in methods.values()])
    if not np.isfinite(b).all():
        raise ValueError("not a common mask")
    coef, _, rank, sv = np.linalg.lstsq(design, b, rcond=None)
    if rank < design.shape[1] or not sv[-1] or sv[0] / sv[-1] >= 20:
        return dict(status="rank or conditioning")
    amp = np.hypot(coef[2], coef[3])
    peak = np.arctan2(coef[3], coef[2]) * 60 / FREQUENCY
    residual = np.sqrt(np.mean((b - design @ coef)**2, axis=0))
    label = "ok" if np.min(amp) >= threshold else "weak amplitude"
    result = dict(status=label, condition=float(sv[0]/sv[-1]), estimates={})
    for i, solver in enumerate(methods):
        result["estimates"][solver] = dict(amplitude=float(amp[i]), residual_rms=float(residual[i]),
                                           peak_min=float(peak[i]), error_min=wrap(peak[i] - peak[0]))
    return result


def lag(records, flow=False, common=None, mode="full"):
    if tuple(records) != ("observed", "sturgeon", "dsm2"):
        raise ValueError("need ordered paired signals")
    valid = np.logical_and.reduce([np.isfinite(y) for y in records.values()])
    if common is not None:
        valid &= common
    if mode == "hourly":
        valid &= np.arange(len(valid)) % 4 == 3
    ids = np.flatnonzero(valid)
    overlap = support(ids, len(valid))
    if not overlap["qualified"]:
        return dict(**overlap, status="insufficient shared hours")
    return dict(**overlap, **fit(ids, records, 10 if flow else .1, single=(mode == "single")))


def signed_timing(groups, mode):
    """Fit one common mask for both controls, local level and local discharge."""
    common = np.logical_and.reduce([np.isfinite(y) for group in groups.values() for y in group.values()])
    fits = {name: lag(data, name == "flow", common, mode) for name, data in groups.items()}
    result = dict(fits=fits, comparison={})
    if any(r["status"] != "ok" for r in fits.values()):
        return result
    for who in ("sturgeon", "dsm2"):
        phase = {k: data["estimates"][who]["error_min"] for k, data in fits.items()}
        difference = wrap(phase["flow"] - phase["SGA"])
        mean_reference = wrap(phase["OLD"] + .5 * wrap(phase["ORX"] - phase["OLD"]))
        result["comparison"][who] = dict(flow_minus_local_min=difference,
                                         local_minus_main_min=wrap(phase["SGA"] - mean_reference),
                                         controls_within_15=bool(max(abs(phase["OLD"]), abs(phase["ORX"])) < 15),
                                         flow_leads_local_30=bool(difference < -30))
    return result


def level_score(obs, model):
    ids = np.flatnonzero(np.isfinite(obs))
    result = support(ids, len(obs))
    if len(ids) < 24:
        return result
    delta = model[ids] - obs[ids]
    bias = float(delta.mean())
    rms = float(np.sqrt(np.mean(delta**2)))
    centred = float(np.std(delta))
    if not np.isclose(rms**2, bias**2 + centred**2, atol=1e-10):
        raise ArithmeticError("height decomposition")
    return dict(**result, rms_ft=rms, bias_ft=bias, demeaned_ft=centred)
