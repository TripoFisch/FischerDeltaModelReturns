"""Reconstruct heat exchange and partition point response by flux direction."""

import os
from pathlib import Path

import numpy as np
from campaign import TARGETS, cross, fingerprint, report, survival
from networklag import setup
from pointbias import basis, target_series

CASES = ("cool", "warm", "day", "fraction")
METHODS = (
    "channel",
    "damped",
    "hold4",
    "local4",
    *[k + str(h) for h in (0, 4) for k in ("original", *CASES)],
)


def forcing(d, x, meta):
    case, packet, _, receipt = cross.prepare(
        d, Path(os.environ["W"]), Path(os.environ["X"])
    )
    assert case[1] == meta["water"]
    assert receipt["cycle"] == meta["cycle"] and packet["issue"] == meta["issue"]
    _, _, air = cross.inputs(case, packet, "C")
    clock = case[-1]
    ind = np.searchsorted(clock, x["times"])
    np.testing.assert_array_equal(clock[ind], x["times"])
    values = []
    coeff = []
    for i, temp in zip(ind, x["temperature"], strict=True):
        values.append(air.flux(i, temp))
        coeff.append((air.flux(i, temp - 0.1) - air.flux(i, temp + 0.1)) / 0.2)
    np.testing.assert_array_equal(np.asarray(coeff), x["derivative"])
    q = np.asarray(values)
    assert np.isfinite(q).all()
    return q


def fraction(q):
    cool = q < 0
    net = np.empty_like(q, dtype=float)
    share = np.empty_like(net)
    for j in range(0, len(q), 96):
        day = q[j : j + 96]
        net[j : j + 96] = np.sum(day, axis=0) < 0
        total = np.abs(day).sum(axis=0)
        cooling = np.maximum(-day, 0).sum(axis=0)
        share[j : j + 96] = np.divide(
            cooling, total, out=np.zeros_like(total), where=total > 0
        )
    assert np.all((share >= 0) & (share <= 1))
    return {"cool": cool, "warm": ~cool, "day": net, "fraction": share}


def compute(d):
    meta, x, data = setup(d)
    q = forcing(d, x, meta)
    fractions = fraction(q)
    survival_by_mode = {
        k: survival(x["derivative"] * r, x["depth"]) for k, r in fractions.items()
    }
    error = float(
        abs(survival_by_mode["cool"] * survival_by_mode["warm"] - x["remaining"]).max()
    )
    assert error < 1e-11
    peaks = {
        s: [
            float(np.mean(q[:, j])),
            float(np.mean(fractions["cool"][:, j])),
            float(np.mean(fractions["day"][:, j])),
            float(np.mean(fractions["fraction"][:, j])),
        ]
        for j, s in enumerate(TARGETS)
    }
    meta["forcing"] = {"error": error, "digest": fingerprint(q), "summary": peaks}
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
            for k, f in survival_by_mode.items():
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
    report("convective", METHODS, compute)
