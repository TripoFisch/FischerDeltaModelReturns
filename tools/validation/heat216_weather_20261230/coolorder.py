"""Timing controls for simulated thermal damping at the sensor."""

from pathlib import Path

import numpy as np
from campaign import LOCAL, fingerprint, read, report, survival
from convective import forcing, fraction
from fdmr_plugins.river_routing.heat import RHO_CP
from networklag import setup
from pointbias import basis, target_series

CASES = ("day", "constant", "half", "reverse", "shift", "opposite", "rolling")
METHODS = (
    "channel",
    "damped",
    "hold4",
    "local4",
    *[k + str(h) for h in (0, 4) for k in ("original", *CASES)],
)


def timed(q, g, h):
    intervals = 900 * g / (RHO_CP * h)
    intervals[0] = 0.0
    rates = fraction(q)["day"]
    cool = intervals * rates
    total = intervals.sum(axis=0)
    scale = np.divide(
        cool.sum(axis=0), total, out=np.zeros_like(total), where=total > 0
    )
    running = np.cumsum(np.vstack([np.zeros((1, q.shape[1])), q]), axis=0)
    daily = running[96:] - running[:-96]
    rolling = np.pad(daily, ((95, 0), (0, 0)), mode="edge") < 0
    amounts = {
        "day": cool,
        "constant": intervals * scale,
        "half": intervals * 0.5,
        "opposite": intervals * (1 - rates),
        "reverse": np.vstack((cool[:1], cool[:0:-1])),
        "shift": np.vstack((cool[:1], np.roll(cool[1:], 7 * 96, axis=0))),
        "rolling": intervals * rolling,
    }
    kernels = {k: np.exp(-np.cumsum(a, axis=0)) for k, a in amounts.items()}
    np.testing.assert_allclose(
        kernels["day"], survival(g * rates, h), atol=1e-11, rtol=0
    )
    err = max(
        float(abs(kernels[k][-1] - kernels["day"][-1]).max())
        for k in ("constant", "reverse", "shift")
    )
    assert err < 1e-11
    return kernels, {"error": err, "fraction": [float(scale.min()), float(scale.max())]}


def signed(d, x, meta):
    stored = LOCAL / "inputs" / (d + "-flux.npy")
    path = Path(__file__).resolve().parent / "convective.json"
    old = read(path)["issues"][d]["meta"]["forcing"]["digest"]
    if stored.is_file():
        q = np.load(stored)
    else:
        q = forcing(d, x, meta)
        assert fingerprint(q) == old
        np.save(stored, q)
    assert fingerprint(q) == old
    return q


def compute(d):
    meta, x, data = setup(d)
    q = signed(d, x, meta)
    weights, meta["matching"] = timed(q, x["derivative"], x["depth"])
    forecasts = {}
    for lag in (0, 4):
        log = meta[str(lag)] = {}
        for s, j, controls, proof, parts in target_series(x, data, lag):
            log[s] = proof
            if not proof["qualified"]:
                continue
            out = forecasts.setdefault(s, {})
            out.update(controls)
            now = basis(*parts)
            y = parts[0]
            out["original" + str(lag)] = now["original"]
            for k, f in weights.items():
                out[k + str(lag)] = y + f[:, j] * (now["shared"] - y)
    return (
        {
            s: {k: v[k] for k in METHODS}
            for s, v in forecasts.items()
            if set(v) == set(METHODS)
        },
        x["times"],
        meta,
    )


if __name__ == "__main__":
    report("coolorder", METHODS, compute)
