"""Forecast-only runoff alternatives. Later rain is deliberately absent."""

from unittest.mock import patch

import gauges_rain
import numpy as np
import pulse_rain
import training
from junction_rain import discharge
from rainfall import physics

from carry_route import METHODS, chain
from lateral_route import fit_lateral, lower
from route_inputs import loc, read


def calibration():
    with (
        patch.object(gauges_rain, "loc", loc),
        patch.object(training, "loc", loc),
        patch.object(pulse_rain, "loc", loc),
    ):
        grid, _rain, _ = training.history()
        phase = pulse_rain.snow_fraction()
    fit = read("lag-fit")
    fit["winter"] = fit_lateral(fit)
    return grid, phase, read("parameters"), fit


def smear(p, mode):
    # Pre-issued totals are unchanged. A late pulse cannot move before issue
    # or past the 14-day forecast, so end bins have an asymmetric response.
    ij = np.arange(len(p))
    distance = ij[:, None] - ij
    if mode == "shift":
        q = np.zeros_like(p)
        for j, x in enumerate(p):
            q[max(0, j - 1)] += 0.5 * x
            q[min(len(q) - 1, j + 1)] += 0.5 * x
    else:
        sigma = {"spread": 1.0, "growing": 0.2 + 0.08 * ij}[mode]
        gain = np.exp(-0.5 * (distance / sigma) ** 2)
        q = (gain / gain.sum(0)) @ p
    assert np.allclose(q.sum(0), p.sum(0))
    return q


def branches(gefs, h, x, params, day):
    from datetime import date, timedelta

    grid, phase, models, _ = params
    weather = gefs[:, 0, :]
    intervals = [(date.fromisoformat(day) + timedelta(days=k)).month for k in range(15)]
    cold = weather * phase[intervals, :, 1]
    fields = {"direct": weather, "season": cold}
    for mode in ("spread", "growing", "shift"):
        fields[mode] = smear(weather, mode)
    outputs = {}
    for key, precip in fields.items():
        results = physics(
            np.stack([precip, precip], axis=1), grid, h, x, models["runoff"]
        )
        for variant in ("linear", "tank"):
            outputs[key + "-" + variant] = results[variant]
    # A second starting-condition test lets measured flow partly persist on
    # the first days before trusting an independent rainfall response.
    wet = np.minimum(1, x[2:5] / np.quantile(grid[:, 2:5], 0.95, axis=0))
    taper = np.exp(-np.arange(1, 15)[:, None] / 2)
    linear = outputs["growing-linear"]
    outputs["blend"] = (1 - taper * wet) * linear + taper * wet * x[2:5]
    outputs["wet"] = wet * outputs["growing-tank"] + (1 - wet) * linear
    # An empirical wetness rank gives the two rules distinct authority.
    rank = np.mean(grid[:, 2:5] <= np.mean(h[-14:, 2:5], 0), 0)
    outputs["rank"] = rank * outputs["growing-tank"] + (1 - rank) * linear
    return {k: discharge(v, x, models["routing"])[:, -1] for k, v in outputs.items()}


def assemble(hist, current, params, day, native, gefs):
    _, _, _, fit = params
    f = {}
    volumes = {}
    intervals = {}
    for name, y in [("hold", current), ("prior", hist[-1])]:
        f[name] = np.tile(y[5:8], (14, 1))
    for kind, array in native.items():
        if array is None:
            continue
        v = array[20:, :3].reshape(14, 24, 3, -1).mean(1)
        if kind == "det":
            f["det"] = v[:, :, 0]
            continue
        f["mean"] = v.mean(2)
        f["median"] = np.median(v, axis=2)
        intervals["native"] = np.quantile(v, [0.1, 0.9], axis=2)
    for forcing in ("hold", "mean"):
        if forcing not in f:
            continue
        for rule in METHODS:
            label = forcing + "-" + rule
            f[label], volumes[label] = chain(f[forcing][:, 0], hist, current, fit, rule)

    if "mean" in f:
        for rule in ("offset", "free", "capped"):
            label = "mean-winter-" + rule
            f[label], volumes[label] = lower(f["mean"][:, 0], hist, current, fit, rule)
        initial = current[5:8] - native["hefs"][0, :3].mean(1)
        f["anchor"] = np.maximum(
            0, f["mean"] + initial * np.exp(-np.arange(2, 16)[:, None] / 1.5)
        )
    if gefs is not None:
        heads = branches(gefs, hist[:, :6], current[:6], params, day)
        for key, v in heads.items():
            rule = "bypass"
            label = "local-" + key
            f[label], volumes[label] = chain(v, hist, current, fit, rule)
        for rule in METHODS:
            label = "motion-" + rule
            f[label], volumes[label] = chain(
                heads["growing-linear"], hist, current, fit, rule
            )
        for rule in ("offset", "free", "capped"):
            label = "motion-winter-" + rule
            f[label], volumes[label] = lower(
                heads["growing-tank"], hist, current, fit, rule
            )
        if "mean" in f:
            proposal = f["motion-bypass"]
            gap = proposal - f["mean-bypass"]
            direct = f["mean"]
            f["mix"] = (direct + proposal) / 2
            f["half"] = np.maximum(0, direct + 0.5 * gap)
            f["stage"] = np.maximum(0, direct + gap / (2 + (direct / fit["q95"]) ** 2))
            factor = 1 / (2 + (direct / fit["q95"]) ** 2)
            soil = f["local-growing-tank"] - f["mean-bypass"]
            f["soilstage"] = np.maximum(0, direct + soil * factor)
            agreement = np.where(
                soil * gap > 0, np.sign(soil) * np.minimum(abs(soil), abs(gap)), 0
            )
            f["agree"] = np.maximum(0, direct + agreement * factor)
            lo, hi = intervals["native"]
            intervals["union"] = np.stack(
                [np.minimum(lo, proposal), np.maximum(hi, proposal)]
            )
            magnitude = np.abs(proposal - direct)
            factor = np.sqrt(np.arange(1, 15)[:, None] / 14)
            width = np.minimum(magnitude * 0.5, hi - lo) * factor
            intervals["bounded"] = np.stack([np.maximum(0, lo - width), hi + width])
            shift = np.maximum(-lo, (proposal - direct) / 4)
            intervals["recenter"] = intervals["native"] + shift
    return f, intervals, volumes
