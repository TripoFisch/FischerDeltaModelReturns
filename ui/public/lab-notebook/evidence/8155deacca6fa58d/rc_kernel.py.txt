"""Causal daily response of an outlet to a spatially uniform heat input."""

from math import factorial

import numpy as np
from hz_budget import LOSS

SHAPES = ("one", "two", "plug", "double", "broad", "erlang2", "erlang4")
A = 1 / 3
B = 1 - A
POINTS, WEIGHTS = np.polynomial.legendre.leggauss(24)


def survival(z, name):
    # z is age times bulk water replacements per day.
    if name == "one":
        return np.exp(-z)
    if name == "two":
        return (B * np.exp(-z / B) - A * np.exp(-z / A)) / (B - A)
    if name == "broad":
        return (np.exp(-z / 0.5) + np.exp(-z / 1.5)) * 0.5
    if name in ("erlang2", "erlang4"):
        n = int(name[-1])
        v = n * z
        return np.exp(-v) * sum(v**j / factorial(j) for j in range(n))
    raise ValueError(name)


def gain(q, name):
    # Stationary unit-step response from the travel-time Laplace transform.
    q = np.asarray(q)
    f = LOSS / q
    if name == "one":
        return 1 - 1 / (1 + f)
    if name == "two":
        return 1 - 1 / ((1 + A * f) * (1 + B * f))
    if name == "broad":
        return 1 - 0.5 / (1 + 0.5 * f) - 0.5 / (1 + 1.5 * f)
    if name == "plug":
        return 1 - np.exp(-f)
    if name == "double":
        return 1 - 0.5 * np.exp(-0.5 * f) - 0.5 * np.exp(-1.5 * f)
    if name in ("erlang2", "erlang4"):
        n = int(name[-1])
        return 1 - (1 + f / n) ** (-n)
    raise ValueError(name)


def weights(q, name, length=14):
    # Convolution of a constant daily input with a daily averaging window.
    # Exact support endpoints account for sharp fronts in the plug cases.
    assert np.isfinite(q).all() and (q > 0).all() and name in SHAPES
    j = np.arange(length)[None, :, None]
    r = q[:, None, None]

    def contribution(lo, hi, bound):
        if bound is not None:
            hi = np.maximum(lo, np.minimum(hi, bound / r))
        radius = (hi - lo) * 0.5
        u = (hi + lo) * 0.5 + radius * POINTS
        w = LOSS * np.exp(-LOSS * u) * (1 - np.abs(j - u))
        if bound is None:
            w = w * survival(r * u, name)
        return (w * radius) @ WEIGHTS

    def integrate(bound):
        return contribution(np.maximum(0, j - 1), j, bound) + contribution(
            j, j + 1, bound
        )

    if name == "double":
        c = 0.5 * (integrate(0.5) + integrate(1.5))
    elif name == "plug":
        c = integrate(1.0)
    else:
        c = integrate(None)
    assert (
        c.shape == (len(q), length)
        and (c >= 0).all()
        and (c.sum(1) <= gain(q, name) + 1e-12).all()
    )
    return c


def convolve(c, d):
    assert c.shape == d.shape
    out = np.zeros_like(d, dtype=float)
    for i in range(c.shape[1]):
        out[:, i:] += c[:, i : i + 1] * d[:, : d.shape[1] - i]
    return out


def remember(d, q):
    # Earliest value is the issue-day zero anomaly. The decay is causal
    # within the issued sequence. There are no later measurements here.
    value = np.zeros_like(q, dtype=float)
    series = []
    for x in d.T:
        value = np.minimum(value * np.exp(-q), x)
        series.append(value)
    return np.stack(series, axis=1)
