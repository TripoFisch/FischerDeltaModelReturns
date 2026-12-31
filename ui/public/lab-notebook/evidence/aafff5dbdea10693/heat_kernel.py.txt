"""Exact linear source responses with the same conservative donor clock."""

import itertools
from types import SimpleNamespace

import numpy as np
from acquire import ensure
from surface import WATER_RHO_CP
from transport_steps import advance, directed


def distribute(area, flux, sigma, deposit):
    """Convert W/m² to °C m³ per second before transporting temperature."""
    ensure(
        np.all(area > 0) and np.all(sigma > 0) and np.isclose(sigma.sum(), 1.0),
        "nonpositive area or layer",
    )
    ensure(deposit in ("surface", "mixed"), "unknown heat path")
    weights = sigma.copy()
    if deposit == "surface":
        weights[:] = 0.0
        weights[0] = 1.0
    return (weights[:, None] * (area * flux)[None, :] / WATER_RHO_CP).ravel()


def sources(area, net, sun, sigma, deposit):
    # Solar samples bracket each half hour. Apply their mean, leaving the
    # effective input the same regardless of the number of transport steps.
    unit = distribute(area, np.ones_like(area), sigma, deposit)
    archived = distribute(area, net, sigma, deposit)
    beams = [
        distribute(area, (row + after) * 0.5, sigma, deposit)
        for row, after in itertools.pairwise(sun)
    ]
    return np.stack([np.stack((unit, archived, beam)) for beam in beams])


def solve(plan, initial, forcing):
    """No forecast file, final concentration or fitted rate enters this advance."""
    ensure(
        plan.V.shape == (len(plan.counts) + 1, len(initial[0])) and np.all(plan.V > 0),
        "invalid water",
    )
    ensure(
        initial.ndim == 2 and len(initial) == 2 and np.isfinite(initial).all(), "invalid property"
    )
    ensure(
        forcing.ndim == 3
        and len(forcing) == len(plan.counts)
        and forcing.shape[2] == len(plan.V[0])
        and np.isfinite(forcing).all(),
        "invalid heating",
    )
    c = np.vstack((initial, np.zeros_like(forcing[0])))
    start = c @ plan.V[0]
    total = abs(c) @ plan.V[0]
    source = np.zeros_like(total)
    external = np.zeros_like(total)
    relative = np.zeros_like(total)
    maximum = 0.0
    for k, count in enumerate(plan.counts):
        v = plan.V[k]
        dt = plan.block / count
        addition = dt * forcing[k]
        source[2:] += addition.sum(axis=1) * count
        total[2:] += abs(addition).sum(axis=1) * count
        for j in range(count):
            z = (j + 0.5) / count
            w = (1.0 - (j + 1) / count) * plan.V[k] + ((j + 1) / count) * plan.V[k + 1]
            q = (1.0 - z) * plan.Q[k] + z * plan.Q[k + 1]
            s = directed(plan.L, plan.R, v, w, q, dt, False)
            maximum = max(maximum, s.cfl)
            delta = c * s.adjustment
            external += delta.sum(axis=1)
            total += abs(delta).sum(axis=1)
            for idx in range(len(c)):
                c[idx], _, _, _ = advance(s, c[idx], False)
            c[2:] += addition / w
            v = w
        residual = abs(c @ v - start - source - external)
        relative = np.maximum(relative, residual / np.maximum(total, 1.0))
        ensure(np.max(relative) < 5e-12, "heat or transport budget")
    ensure(np.isfinite(c).all(), "missing temperature")
    budget = [
        {
            "initial": float(a),
            "final": float(b),
            "external": float(e),
            "source": float(f),
            "scale": float(t),
            "max_relative": float(o),
        }
        for a, b, e, f, t, o in zip(start, c @ v, external, source, total, relative)
    ]
    return SimpleNamespace(values=c, budget=budget, steps=int(sum(plan.counts)), maximum=maximum)


def rate(x, y, w):
    """Volume-weighted least squares through the origin, in W/m²."""
    ensure(
        x.shape == y.shape == w.shape and np.all(w > 0.0) and np.all(x > 0.0),
        "invalid response weights",
    )
    denom = float(w @ (x * x))
    ensure(denom > 0, "insufficient surface support")
    q = float(w @ (x * y) / denom)
    ensure(np.isfinite(q), "unstable tendency")
    return q


def fit(area, sun, unit, reference, base, weight, stop):
    return {
        "end": int(stop),
        "count": int(area.sum()),
        "total": rate(unit[area], (reference - base)[area], weight[area]),
        "other": rate(unit[area], (reference - base - sun)[area], weight[area]),
    }


def alternatives(base, unit, archive, solar, prior, start):
    options = {
        "signed": base + archive,
        "inverted": base - archive,
        "solar": base + solar,
        "signed_solar": base + archive + solar,
        "inverted_solar": base - archive + solar,
    }
    for tag, item in prior.items():
        ensure(item["end"] == start, "nonconsecutive heat estimate")
        options[tag] = base + item["total"] * unit
        options[tag + "_solar"] = base + item["other"] * unit + solar
    return options


def compare(start, target, methods, sites, area, volume):
    scores = {}
    for key, mask in sites.items():
        if not mask.any():
            continue
        zone = {}
        for label, values in methods.items():
            error = values[mask] - target[mask]
            delta = abs(error) - abs(start[mask] - target[mask])
            rms = float(np.sqrt(np.average(error * error, weights=volume[mask])))
            bias = float(np.average(error, weights=volume[mask]))
            zone[label] = {
                "volume_rms": rms,
                "volume_bias": bias,
                "area_rms": float(np.sqrt(np.average(error * error, weights=area[mask]))),
                "bias_fraction": (bias / rms) ** 2 if rms else None,
                "improved": int((delta < -1.0e-10).sum()),
                "worse": int((delta > 1.0e-10).sum()),
            }
        scores[key] = zone
    return scores
