"""Allow drift where movement persists or follows connected channel forecasts."""

import numpy as np
from memory import smooth

NAMES = ("path", "restore", "coherent", "joint")


def persistence(displacement):
    """Unsigned fraction of smoothed travel retained, including reversals."""
    if (
        not len(displacement)
        or displacement[0] != 0
        or not np.isfinite(displacement).all()
    ):
        raise ValueError("invalid trajectory")
    travel = np.cumsum(np.abs(np.diff(displacement, prepend=0.0)))
    return np.clip(
        np.divide(
            np.abs(displacement),
            travel,
            out=np.zeros_like(travel, dtype=float),
            where=travel > 0,
        ),
        0.0,
        1.0,
    )


def consensus(site, movement, weights):
    local = movement[site]
    if len(weights) < 2:
        return np.zeros_like(local)
    if (
        site in weights
        or any(x < 0 for x in weights.values())
        or not np.isclose(sum(weights.values()), 1.0)
    ):
        raise ValueError("invalid channel support")
    vote = sum(w * np.sign(movement[other]) for other, w in weights.items())
    return np.clip(vote * np.sign(local), 0.0, 1.0)


def displacement(h, forecast):
    x = smooth(h, forecast)
    return x - x[0]


def release(h, base, w, ratio, agreement):
    ramp = np.minimum(1.0, h / 50.0)
    if not (
        0 <= w <= 1
        and all(np.all((v >= 0) & (v <= 1)) for v in (ramp, ratio, agreement))
    ):
        raise ValueError("invalid weight")
    envelope, combined, damped, amplitude, issued = (
        np.asarray(base[m])
        for m in ("envelope", "combined", "damped", "amplitude", "issued")
    )
    raw = w * amplitude + (1.0 - w) * issued
    curves = {
        "path": envelope + ramp * ratio * (damped - envelope),
        "restore": combined + ramp * ratio * (raw - combined),
        "coherent": combined + ramp * agreement * (raw - combined),
        "joint": combined + ramp * ratio * agreement * (raw - combined),
    }
    if not all(np.isfinite(v).all() and (v >= 0).all() for v in curves.values()):
        raise ValueError("invalid concentration")
    return curves
