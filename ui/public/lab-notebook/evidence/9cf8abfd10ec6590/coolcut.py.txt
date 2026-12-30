"""Reconstruct the rolling point estimate under each archived weather cutoff."""

import os
from pathlib import Path

import numpy as np
from campaign import LAYOUT, LOCAL, TARGETS, cross, fingerprint, read, report, survival
from coolorder import timed
from networklag import SITES, setup
from pointbias import basis, target_series
from run_weather import MODES, archive, digest, screened

PAIR = {k: ("channel" if k == "all" else "water_" + k) for k in MODES}
METHODS = tuple(m for k in MODES for m in (PAIR[k], k))
ROOT = Path(__file__).resolve().parent


def substitute(d, k, x, data, case, sky):
    source = LOCAL / "forcing" / k
    path = source / (d + "-all.npz")
    status = read(source / (d + "-receipt.json"))
    assert status["columns"] == digest(path)
    assert status["water"] == case[1]
    n = len(x["times"])
    with np.load(path) as rows:
        np.testing.assert_array_equal(rows["times"][:n], x["times"])
        y = rows["temperatures"][:n, [list(LAYOUT).index(s) for s in TARGETS]].astype(
            float
        )
    packet, reach = screened(case[3], sky, k)
    assert reach == status["supported_s"]
    _, _, air = cross.inputs(case, packet, "C")
    times = case[-1]
    at = np.searchsorted(times, data["clock"])
    np.testing.assert_array_equal(times[at], data["clock"])
    matrix = np.column_stack(
        [getattr(air, q)[at] for q in ("air", "dew", "wind", "sun", "cloud")]
    )
    np.testing.assert_allclose(matrix[:672], data["air"][:672], rtol=0, atol=1e-12)
    np.testing.assert_allclose(matrix[:, 3:], data["air"][:, 3:], rtol=0, atol=1e-12)
    f = []
    g = []
    for i, v in zip(at[672:], y, strict=True):
        f.append(air.flux(i, v))
        g.append((air.flux(i, v - 0.1) - air.flux(i, v + 0.1)) / 0.2)
    q = np.asarray(f)
    coef = np.asarray(g)
    if k == "all":
        np.testing.assert_array_equal(x["temperature"], y)
        np.testing.assert_array_equal(x["derivative"], coef)
        np.testing.assert_allclose(matrix, data["air"], rtol=0, atol=1e-12)
    weights, _ = timed(q, coef, x["depth"])
    variant = {
        **x,
        "temperature": y,
        "derivative": coef,
        "remaining": survival(coef, x["depth"]),
    }
    donor = {**data, "base": y[:, [TARGETS.index(s) for s in SITES]], "air": matrix}
    proof = {
        "air": fingerprint(matrix),
        "net_flux": fingerprint(q),
        "columns": status["columns"],
        "derivative": fingerprint(coef),
        "cut": reach,
    }
    return variant, donor, weights["rolling"], proof


def compute(d):
    meta, x, data = setup(d)
    case, _, _, _ = cross.prepare(d, Path(os.environ["W"]), Path(os.environ["X"]))
    _, sky, _, _ = archive(d)
    meta["source"] = {}
    forecasts = {}
    for k in MODES:
        matrix, controls, r, m = substitute(d, k, x, data, case, sky)
        meta["source"][k] = m
        for s, j, _ctrl, proof, parts in target_series(matrix, controls, 0):
            if not proof["qualified"]:
                continue
            y = parts[0]
            result = basis(*parts)
            current = forecasts.setdefault(s, {})
            current[PAIR[k]] = y
            current[k] = y + r[:, j] * (result["shared"] - y)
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
    report("coolcut", METHODS, compute)
