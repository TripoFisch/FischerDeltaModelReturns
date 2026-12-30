"""Stress the verification metric analytically without changing prediction inputs."""

import numpy as np
from history_lock import run
from liberty import pairs
from thermal_point import PAST


def perturbation(y, first, last, days, old, new):
    def transform(v):
        return v if first is None else v[last] - v[first]

    n = len(transform(y))
    if n == 0:
        raise ValueError("Need at least one shared observation")
    e = transform(old - y)
    f = transform(new - y)
    delta = float(np.mean(f * f - e * e))
    # E_new(y+x)-E_old(y+x) = delta + gradient @ x.
    gradient = -2 * (f - e) / n
    if first is not None:
        gradient = np.bincount(last, weights=gradient, minlength=len(y)) - np.bincount(
            first, weights=gradient, minlength=len(y)
        )
        assert abs(gradient.sum()) < 1e-9
    _, bins = np.unique(days, return_inverse=True)
    bydate = np.bincount(bins, weights=gradient)
    one = float(gradient.sum())
    day = float(abs(bydate).sum())
    individual = float(abs(gradient).sum())
    for actuator, maximum in (
        (np.ones_like(y) * np.sign(one), abs(one)),
        (np.sign(bydate[bins]), day),
        (np.sign(gradient), individual),
    ):
        for shift in (-0.10, 0.10):
            test = transform(shift * actuator)
            measured = np.mean((f - test) ** 2 - (e - test) ** 2)
            assert abs(measured - delta - shift * maximum) < 1e-9
    return {
        "n": n,
        "delta": delta,
        "constant": one,
        "day": day,
        "individual": individual,
    }


class Study:
    name = "changebound"

    def compute(self, z, controls, idx, y, lead):
        day = z.original.state.reach.clock_s[PAST:][idx] // 86400
        args = day, controls["physical"][idx], controls["pair"][idx]
        first, last = pairs(lead)
        return {
            "all": perturbation(y, None, None, *args),
            "changes": perturbation(y, first, last, *args),
            "start": int(min(day)),
            "end": int(max(day)),
        }


if __name__ == "__main__":
    run([Study()])
