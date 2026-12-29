"""Compound-section discharge. Interfacial shear is internal to the section."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares

from flume_measurements import ROUGH, G


@dataclass(frozen=True)
class Params:
    main: float
    bench: float
    drag: float


def speed(area, perimeter, n, slope):
    wet = (area > 0) & (perimeter > 0)
    radius = np.divide(area, perimeter, out=np.zeros_like(area), where=wet)
    return np.sqrt(slope) * radius ** (2 / 3) / n


def coupled(v, wet, k, slope):
    """Solve for the ratio of slower to faster speed, then the fast speed.

    Driving force per unit water density is g*A*S. Each part experiences
    bed drag equal to its driving force times (speed/free_speed)^2. Drag
    across the internal cut is k*wet_height*dV*abs(dV) with opposite signs.
    Ordering by free speed avoids cancellation in the quadratic solution.
    """
    if np.all(np.asarray(k) == 0):
        return v.copy()
    assert np.all(np.asarray(k) >= 0)
    both = (wet.area.min(-1) > 1.0e-15) & (wet.interface > 0)
    u, w = v.max(-1), v.min(-1)
    driving = G * wet.area * np.asarray(slope)[..., None]
    reverse = v[..., 0] < v[..., 1]
    f = np.where(both, np.where(reverse, driving[..., 1], driving[..., 0]), 1.0)
    slow = np.where(both, np.where(reverse, driving[..., 0], driving[..., 1]), 1.0)
    b = 1 / np.where(both, u, 1.0) ** 2
    a = 1 / np.where(both, w, 1.0) ** 2
    d = k * wet.interface * (1 / f + 1 / slow)
    ratio = (b + d) / (d + np.sqrt(a * b + d * (a - b)))
    quick = 1 / np.sqrt(b + (k * wet.interface / f) * (1 - ratio) ** 2)
    other = quick * ratio
    new = np.stack(
        [np.where(reverse, other, quick), np.where(reverse, quick, other)], axis=-1
    )
    return np.where(both[..., None], new, v)


def balance(wet, p, rough, slope, model="exchange"):
    a = wet.area
    slope = np.asarray(slope)
    if model == "single":
        u = speed(a.sum(-1), wet.perimeter.sum(-1), p.main, slope)
        return np.broadcast_to(u[..., None], a.shape).copy()
    # One vertical cut per wet floodplain. The full cut is counted on each
    # adjoining subsection only in the wall-like sensitivity.
    n = np.array([p.main, p.bench if rough else p.main])
    perimeter = wet.perimeter
    if model == "wall":
        perimeter = perimeter + wet.interface[..., None]
    v = speed(a, perimeter, n, slope[..., None])
    if model in ("divided", "wall"):
        return v
    if model != "exchange":
        raise ValueError(model)
    return coupled(v, wet, p.drag, slope)


def flux(wet, p, rough, slope, model="exchange"):
    v = balance(wet, p, rough, slope, model)
    return np.sum(v * wet.area, axis=-1)


def predict(sec, q, p, model, slope=None):
    rough = sec.name in ROUGH
    water_slope = sec.slope if slope is None else slope

    def forward(depth):
        return flux(sec.wet(depth), p, rough, water_slope, model)

    stage = sec.invert(q, forward)
    area, width = sec.wet(stage).totals()
    return stage, area, width, forward(stage) - q


def calibrate(dataset, model, k=None):
    """Fit only supplied sections. Log errors give each flow equal scale."""
    rough = any(sec.name in ROUGH for sec, _, _, _ in dataset) and model != "single"
    prepared = []
    for sec, stage, q, s in dataset:
        prepared.append((sec.wet(stage), sec.name in ROUGH, s, q))
    initial = [0.01]
    lo = [0.004]
    hi = [0.035]
    if rough:
        initial.append(2.0)
        lo.append(1.0)
        hi.append(10.0)
    if model == "exchange" and k is None:
        initial.append(0.01)
        lo.append(0.0)
        hi.append(0.25)

    def params(x):
        cf = (k if k is not None else x[-1]) if model == "exchange" else 0.0
        return Params(x[0], x[0] * (x[1] if rough else 1.0), cf)

    def errors(x):
        p = params(x)
        return np.concatenate(
            [np.log(flux(wet, p, mode, s, model) / q) for wet, mode, s, q in prepared]
        )

    result = least_squares(
        errors, initial, bounds=(lo, hi), loss="soft_l1", f_scale=0.03, max_nfev=250
    )
    assert result.success
    return params(result.x)


def conserved(sec, h, p):
    wet = sec.wet(h)
    rough = sec.name in ROUGH
    base = balance(wet, p, rough, sec.slope, "divided")
    new = balance(wet, p, rough, sec.slope, "exchange")
    ratio = np.divide(new, base, out=np.ones_like(new), where=base > 0)
    gain = G * sec.slope * wet.area * (1 - ratio**2)
    contrast = new[..., 0] - new[..., 1]
    drag = p.drag * wet.interface * contrast * abs(contrast)
    residual = np.stack((gain[..., 0] - drag, gain[..., 1] + drag), axis=-1)
    assert np.all(new >= 0)
    return np.max(abs(gain.sum(-1))), np.max(abs(residual))
