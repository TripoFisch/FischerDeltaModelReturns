"""Diagnostic passage of recorded water and release changes."""

import numpy as np
from gridley_packet import section
from gridley_wave import evolve
from scipy.special import ndtr

from gl_flags import predictions, windows
from gl_source import YEARS, H, blocks, delay, openings, report, save, stamp

FIT = section()
L = FIT["length_m"]
T = 24


def transit(x, new, factor=1.0):
    # A secant in storage versus discharge gives L times inverse wave
    # celerity. Use the exact derivative when consecutive flows coincide.
    assert np.all(x > 0) and np.all(new > 0)
    coefficient = FIT["scale"] * factor
    b = FIT["power"]
    d = new - x
    gradient = np.divide(new**b - x**b, d, out=b * x ** (b - 1), where=abs(d) > 1e-12)
    hours = L * coefficient * gradient / H
    assert np.all(hours > 0.0)
    return hours


def response(x, ahead, mode="wide", factor=1.0):
    # Each step is a change in release from its preceding hour. Time
    # varying delays can cause intersecting waves. Keep those errors.
    mu = transit(x[:, :-1], x[:, 1:], factor)
    ages = (
        np.arange(x.shape[1] - 2, -1, -1)[None, :, None] + np.asarray(ahead)[None, None]
    )
    if mode == "sharp":
        cdf = np.clip(ages - mu[:, :, None] + 0.5, 0.0, 1.0)
    elif mode == "wide":
        # Nonnegative Gaussian delay, spread 30% of travel time.
        un = (ages / mu[:, :, None] - 1.0) / 0.3
        tail = ndtr(-1.0 / 0.3)
        cdf = np.maximum(0.0, (ndtr(un) - tail) / (1.0 - tail))
    else:
        raise ValueError()
    states = x[:, :1] + np.sum(cdf * np.diff(x, axis=1)[:, :, None], axis=1)
    return states


def fronts(a, hours=(0,), mode="wide", factor=1.0):
    raw = windows(a, T + 1)
    valid = (np.isfinite(raw) & (raw > 0)).all(axis=1)
    out = np.full((len(raw), len(hours)), np.nan)
    if valid.any():
        out[valid] = response(raw[valid], hours, mode, factor)
    return out


def route(x):
    raw = windows(x, T + 1)
    good = np.isfinite(raw).all(axis=1) & (raw > 0).all(axis=1)
    q = np.full(len(raw), np.nan)
    if not good.any():
        return q, {}
    b, proof = evolve(raw[good], (1,))
    q[good] = b[0]
    return q, proof


def measure(q, p, use):
    err = np.where(use, q - p, np.nan)
    n = np.isfinite(err).sum()
    daily = err.reshape(-1, 24)
    counts = np.isfinite(daily).sum(axis=1)
    d = np.nansum(daily, axis=1) / np.maximum(counts, 1)
    return {
        "hour": report(err),
        "daily": report(d[counts >= 18]),
        "signed_observed_gap_m3": np.nansum(err) * H if n else None,
        "negative": (q[use] < 0).sum(),
        "change_3h": report(err - delay(err, 3)),
    }


def hindcast(y, civil):
    t, a, _, _, _, _, _ = openings(y, civil)
    c, _ = predictions(a)
    signals = {}
    mass = {}
    for name, x in (
        ("total", a["total"]),
        ("branches", a["branch"]),
        ("checked", c["flag_6"]),
    ):
        signals[name] = x
        signals[name + "_lag"] = delay(x, 3)
        signals[name + "_sharp"] = fronts(x, mode="sharp")[:, 0]
        signals[name + "_spread"] = fronts(x)[:, 0]
        signals[name + "_wave"], mass[name] = route(x)
    for scale in (0.85, 1.15):
        signals[f"area_{scale}"] = fronts(c["flag_6"], factor=scale)[:, 0]
    for extra in (3, 6, 9):
        signals[f"split_{extra}"] = delay(a["outlet"], 3) + delay(a["low"], 3 + extra)
    permitted = (t >= stamp(f"{y}-05-19")) & np.isfinite(a["flow"])
    simultaneous = permitted & np.logical_and.reduce(
        [np.isfinite(v) for v in signals.values()]
    )
    high = np.abs(a["flow"] - delay(a["flow"], 3)) >= np.maximum(
        10.0, 0.08 * np.maximum(a["flow"], delay(a["flow"], 3))
    )
    result = {
        "eligible": permitted.sum(),
        "common": simultaneous.sum(),
        "mass": mass,
        "common_hours_in_change": (high & simultaneous).sum(),
        "change_runs": len(blocks(t, high & simultaneous)),
    }
    for key, mask in (
        ("together", simultaneous),
        ("changes", simultaneous & high),
        ("available", permitted),
    ):
        result[key] = {k: measure(v, a["flow"], mask) for k, v in signals.items()}
    return result


def synthetic():
    q = np.full(108, 95.0)
    step = q.copy()
    step[34:46] = 155.0
    out = {
        "travel_h_50_100_200": transit(
            np.array([50.0, 100.0, 200.0]), np.array([50.0, 100.0, 200.0])
        ).tolist(),
        "length_m": L,
    }
    for mode in ("sharp", "wide", "wave"):

        def evaluate(x, kind=mode):
            return route(x)[0] if kind == "wave" else fronts(x, mode=kind)[:, 0]

        steady = evaluate(q)
        assert np.nanmax(abs(steady - 95.0)) < 1.0e-9
        result = evaluate(step)
        extra = np.nansum(result - steady) * H
        assert np.nanmin(result) > 0.0
        out[mode] = {
            "excess_in": (step - q).sum() * H,
            "excess_out": extra,
            "minimum": np.nanmin(result),
        }
        if mode != "wave":
            assert abs(extra - out[mode]["excess_in"]) < 1e-6
    return out


if __name__ == "__main__":
    save(
        "motion",
        {
            "synthetic": synthetic(),
            **{
                k: {y: hindcast(y, c) for y in YEARS}
                for k, c in (("fixed", False), ("civil", True))
            },
        },
    )
