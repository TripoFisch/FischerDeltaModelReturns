"""Restore archived quarter-hour model forcings and count every unserved port."""

from time import perf_counter

import numpy as np

from subframe_data import (
    SCENARIOS,
    WINDOW,
    N,
    case,
    mix,
    old,
    read,
    save,
    weights,
    write_private,
)
from triangle_flux import Domain

MODES = ("opening", "uniform", "geometry")


def forcing(z, hourly, step):
    base, target, _frac = weights(step)
    q = z.q[WINDOW]
    factor = step // 4
    actual = np.asarray(hourly["native"])[::factor]
    assert len(actual) == len(base)
    assert np.array_equal(np.asarray(hourly["positions"])[::factor], WINDOW[base])
    correction = q[target] - mix(q[base], step)
    approximate = mix(actual, step)
    assert np.max(abs(approximate + correction - q[target])) < 0.001
    return q[target], approximate, correction


def basis(domain, model):
    carrier, port, sea, checks = domain.unit(model)
    i = domain.internal
    l = domain.first[i] // 3
    r = domain.second[i] // 3
    # Difference in the two tangential velocities at exactly the same face.
    shear = (
        np.einsum("id,idk->ik", domain.tangent[i], carrier[l] - carrier[r])
        / domain.hface[i, None]
    )
    # These diagnostics use still-depth velocities at the centroid and edge.
    speed = carrier / domain.hcell[:, None, None]
    del carrier
    n = float(np.max(abs(speed)))
    checks.update(maximum_unit_speed_ms=n)
    return speed, shear, port, sea, checks


def inspect(domain, model, estimated, ref, signal, stored, base):
    speed, shear, port, sea, checks = base
    n = len(signal)
    magnitude = float(abs(signal).sum(1).max())
    actual = estimated + signal @ port.T
    flux = old.residual(actual, ref)
    sea_error = signal @ (sea - 1.0)
    bounds = {
        k: checks[k] * magnitude
        for k in ("imbalance", "normal", "shore", "unit_contact")
    }
    bounds.update(sea=float(abs(sea_error).max()))
    max_speed = 0.0
    max_jump = 0.0
    energy = 0.0
    jump_energy = 0.0
    costs = 0.0
    coarse = speed.reshape(-1, N)
    for first in range(0, n, 12):
        block = signal[first : first + 12].T
        t0 = perf_counter()
        v = (coarse @ block).reshape(domain.size, 2, -1)
        costs += perf_counter() - t0
        sq = (v * v).sum(1)
        max_speed = max(max_speed, float(np.sqrt(sq.max())))
        energy += float(sq.sum())
        side = shear @ block
        max_jump = max(max_jump, float(abs(side).max()))
        jump_energy += float((side * side).sum())
    stored[model + "_delivered"] = actual
    stored[model + "_sea_error"] = sea_error
    return {
        "signal_L1_m3s": magnitude,
        "bounds_m3s": bounds,
        "contact": flux,
        "peak_centroid_speed_ms": max_speed,
        "rms_centroid_ms": float(np.sqrt(energy / (n * domain.size))),
        "max_shared_tangent_ms": max_jump,
        "rms_shared_tangent_ms": float(np.sqrt(jump_energy / (n * len(shear)))),
        "compute_s": costs,
        "meets_flux": bool(
            not flux["release"] and not flux["sign"] and max(bounds.values()) < 1.0e-6
        ),
    }


def run(name):
    z, _metadata, c = case(name)
    hourly = read("hourly")["cases"][name]
    d = Domain(z, c)
    r = {"domain": d.stats, "models": {}}
    if len(d.missing):
        print(name, "unavailable", d.missing, flush=True)
        return r
    data = {step: forcing(z, hourly, step) for step in (4, 16)}
    traces = {k: {} for k in data}
    for step, (truth, estimated, signal) in data.items():
        traces[step].update(goal=truth, interpolated=estimated, signal=signal)
    for model in MODES:
        cache = basis(d, model)
        row = r["models"][model] = {"units": cache[-1], "spacings": {}}
        for step, values in data.items():
            truth, estimated, signal = values
            summary = inspect(d, model, estimated, truth, signal, traces[step], cache)
            row["spacings"][str(step)] = summary
            print(
                name,
                model,
                step,
                summary["meets_flux"],
                summary["contact"]["max_m3s"],
                summary["bounds_m3s"]["imbalance"],
                summary["max_shared_tangent_ms"],
                flush=True,
            )
        del cache
    r["archives"] = {
        str(k): write_private("boundary-" + name + "-" + str(k), v)
        for k, v in traces.items()
    }
    return r


if __name__ == "__main__":
    save("budgets", {"cases": {k: run(k) for k in SCENARIOS}})
