"""Separate the age of a heat input from the age of the launch error."""

import numpy as np

from archive_hw import LEAD
from score_hw import output

D = np.arange(1, 15)
U = np.arange(1, 25) / 24


def smooth(a):
    # One forecast, not an average over future cycles.
    v = a.copy()
    v[..., 5:] = (a[..., 3:-2] + a[..., 4:-1] + a[..., 5:]) / 3
    return v


def lift(q):
    return (1 - U) * q[:, :, :-1, None] + U * q[:, :, 1:, None]


def heat(w, x, order=1):
    # w is a regional series (issue x day) or a local one (issue x site x day).
    if w.ndim == 2:
        w = w[:, None, :]
    out = np.zeros((*x["active"].shape, 15))
    for j in range(14):
        out[:, :, j + 1] = x["alpha"] ** order * out[:, :, j] + x["gain"] * w[:, :, j]
    return lift(out)


def apply(x, c):
    return x["ref"][..., 3] + np.where(x["active"][:, :, None, None], c, 0.0)


def generate(year, season, x):
    a = x["met"]
    cool = x["alpha"][None, :, None, None] ** LEAD.reshape(14, 24)
    lost = 0.5 * (1 - cool)
    z = smooth(a[:, 1:])
    scale = heat(z, x)
    yield "fresh", apply(x, lost * scale)
    later = z.copy()
    later[:, :5] = 0
    yield "after", apply(x, lost * heat(later, x))
    # The extra factor a**age for each impulse is a second convolution
    # with a squared decay rate, evaluated at daily endpoints.
    yield "age", apply(x, 0.5 * (heat(z, x, order=2) - cool * scale))
    yield "difference", apply(x, lost * heat(smooth(a[:, 1:] - a[:, 0:1]), x))
    rho = x["air_r"]
    current = a[:, 1:] - a[:, :1] * rho**D
    yield "innovate", apply(x, lost * heat(smooth(current), x))
    trend = a[:, None, 1:] - a[:, None, 0:1] * x["alpha"][:, None] ** D
    yield "advection", apply(x, lost * heat(smooth(trend), x))
    assert np.all(np.diff(x["clock"]) == 86400)
    now = current[1:, :13]
    before = current[:-1, 1:]
    f = (now + before) / 2
    weight = abs(now) + abs(before)
    for name, change in (
        (
            "overlap",
            np.where(
                now * before > 0, np.sign(now) * np.minimum(abs(now), abs(before)), 0.0
            ),
        ),
        ("pair", f),
        ("consistent", f * abs(now + before) / np.where(weight > 0, weight, 1.0)),
    ):
        q = np.zeros_like(current)
        q[1:, :13] = change
        yield name, apply(x, lost * heat(q, x))


if __name__ == "__main__":
    output("recovery", generate)
