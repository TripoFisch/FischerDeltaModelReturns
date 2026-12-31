"""Tidal transfer hypotheses calibrated on earlier relative level changes."""
from __future__ import annotations

import numpy as np

from tide_files import STEP
from forward import delta, fit

DAY = 86400//STEP
WEEK = 7*DAY
HORIZON = 14*DAY
BUFFER = 15*3600//STEP
ARMS = ("bands", "overtide", "drag")
PHASE = 2*np.pi/24.


def components(tide):
    """Use prescribed astronomy only, so each centered stencil is available."""
    center = np.arange(BUFFER-1,len(tide)-BUFFER+1)
    # The trailing and leading half samples make a 24 h trapezoidal integral.
    running = np.r_[0.,np.cumsum(tide[BUFFER-1-48:len(tide)-BUFFER+1+48])]
    ends = tide[center-48]+tide[center+48]
    mean = (running[97:]-running[:-97]-.5*ends)/96
    daily = .5*(tide[center]-.5*ends)
    level = tide[center]-mean

    def rate(y):
        return (y[2:]-y[:-2])/(2.*STEP/3600.)

    # The diurnal output passes a 24 h oscillation, cancelling a 12 h wave.
    # Recover the second band by subtraction so no tide is counted twice.
    twice = level-daily
    spread = float(np.std(level[1:WEEK+2]))
    if not np.isfinite(spread) or spread < .01:
        return None,spread
    drive = rate(level)
    scale = float(np.sqrt(np.mean(drive[:WEEK+1]**2)))
    if not np.isfinite(scale) or scale < 1.e-4:
        return None,spread
    overtide = level**2/spread
    return dict(bands=np.column_stack([daily[1:-1], rate(daily)/PHASE,
                                       twice[1:-1], rate(twice)/(2*PHASE)]),
                overtide=np.column_stack([overtide[1:-1],rate(overtide)/(4*PHASE)]),
                drag=(drive*np.abs(drive)/(scale*2*PHASE))[:,None]),spread


def estimate(x, residual, spread):
    if x is None or not np.isfinite(x).all():
        return None,dict(status="weak or absent tide")
    # Differencing attenuates long-period weather residuals and eliminates a
    # datum offset. Only past-to-past measured pairs may constrain this fit.
    lag = 6*3600//STEP
    dz = residual[lag:]-residual[:-lag]
    keep = np.isfinite(dz)
    stats = dict(pairs=int(keep.sum()), eligible=len(keep))
    if keep.mean()<.8:
        return None,dict(stats,status="past pairs")
    dx = (x[lag:WEEK+1]-x[:WEEK+1-lag])[keep]
    if np.min(np.std(dx,axis=0)) < 1.e-5:
        return None,dict(stats,status="weak predictor")
    weights,_,rank,s = np.linalg.lstsq(dx,dz[keep],rcond=None)
    if rank < dx.shape[1] or s[-1]<=0 or s[0]/s[-1]>20:
        return None,dict(stats,status="ill conditioned")
    valid = np.flatnonzero(keep)+lag
    z = x @ weights
    z -= np.mean(z[valid])
    ratio = float(np.sqrt(np.mean(z[valid]**2))/spread)
    stats.update(coef=weights.tolist(),condition=float(s[0]/s[-1]),ratio=ratio)
    if not np.isfinite(ratio) or ratio > .25:
        return None,dict(stats,status="calibration amplitude")
    return z[WEEK:],dict(stats,status="ok")


def compare(y, astro, floor):
    if y.shape!=(WEEK+1,) or not np.isfinite(y[-1]):
        raise ValueError("history extent")
    n = len(astro)-2*BUFFER
    horizon = n-WEEK-1
    if not 0 < horizon <= HORIZON or astro.ndim != 1:
        raise ValueError("astronomy extent")
    _,offset,k = fit(y,astro[BUFFER:],7)
    padded = np.asarray(delta.shifted(astro.tolist(), k["shift"]),dtype=float)*k["scale"]
    wave = padded[BUFFER:-BUFFER]+offset
    if not np.isfinite(wave).all():
        raise ValueError("tide gaps")
    residual = y-wave[:WEEK+1]
    taper = np.maximum(0.,1.-np.arange(horizon+1)/DAY)

    def blend(a):
        out = a+taper*(y[-1]-a[0])
        return np.maximum(out[1:],0) if floor else out[1:]

    base = wave[WEEK:]
    values = dict(tide=blend(base))
    features,spread = components(padded)
    fits = {}
    for name in ARMS:
        change,fits[name] = estimate(features[name] if features else None,residual,spread)
        values[name] = values["tide"] if change is None else blend(base+change)
    return values, dict(core=k,fits=fits)
