"""Bulk dispersion laws and conservative integration on irregular strips."""

from dataclasses import replace

import fdmr_py as f
import numpy as np

from fc_trace import Strips


def profile(u, w, eps, v):
    # v is mean square nonuniformity divided by U². Use constant depth
    # in these idealized alternatives and complete symmetry about y=0.
    assert 0 <= v < 1
    if v == 0:
        return {"power": 0.0, "pockets": 0.0}
    n = (1 / v - 1) / 2
    scale = (w * u) ** 2 / eps
    return {
        "power": scale / (6 * (n + 3) * (2 * n + 3)),
        "pockets": scale * (v / (1 + v)) ** 2 / 12,
    }


def alternatives(u, w, d, star, variance):
    eps = 0.23 * d * star
    base = profile(u, w, eps, variance / u**2)
    shear = max(0, variance - (star / 0.41) ** 2)
    partial = profile(u, w, eps, shear / u**2)
    return base | {k + "_bed": v + 5.93 * d * star for k, v in partial.items()}


def native(u, w, d, star):
    direct = f.fischer_k(u, w, d, star)
    c = f.shear_profile_c()
    eps = f.transverse_mixings([u], [w], [d], [star])[0]
    assert np.isclose(direct, 0.011 * u**2 * w**2 / (d * star), rtol=1e-12, atol=0)
    assert np.isclose(
        direct, c**2 * u**2 * w**2 / (472.5 * 0.23 * d * star), rtol=1e-12, atol=0
    )
    assert np.isclose(
        eps,
        (0.145 + (u / star) * (w / d) ** 1.38 / 3520) * d * star,
        rtol=1e-12,
        atol=0,
    )
    return {
        "river": direct,
        "parabola": c**2 * u**2 * w**2 / (472.5 * eps),
        "bed": 5.93 * d * star,
    }, eps


def ideal(u, w, d, star, n, eps, profile_name="parabola", v=None):
    x = np.abs((np.arange(n) + 0.5) * 2 / n - 1)
    if profile_name == "parabola":
        shape = 1 + f.shear_profile_c() * (1.0 / 3 - x * x)
    elif profile_name == "power":
        p = (1 / v - 1) / 2
        shape = (1 - x**p) * (1 + 1 / p)
    elif profile_name == "pockets":
        shape = (x <= 1 / (1 + v)) * (1 + v)
    elif profile_name == "constant":
        shape = np.ones(n)
    else:
        raise ValueError(profile_name)
    speed = shape * u / shape.mean()
    h = d * np.ones(n)
    return Strips(w / n, h, speed, star, u, np.var(speed), np.ones(n)), eps


def exchange(g, eps=None):
    # Per-face depth-integrated exchange (m²/s). The resistance
    # across a pair of strip centers adds in series.
    assert min(g.depth) > 0 and g.dx > 0
    diffusivity = 0.23 * g.depth * g.star if eps is None else eps
    capacity = diffusivity * g.depth
    return 2 / (1 / capacity[:-1] + 1 / capacity[1:]) / g.dx


def integral(g, eps=None):
    # Integrate the steady transverse balance by cumulative excess
    # discharge and enforce zero flux at the two exterior faces.
    excess = g.dx * g.depth * (g.u - g.mean_u())
    flux = np.cumsum(excess)
    assert abs(flux[-1]) < 1e-12 * max(g.discharge(), 1)
    return np.sum(flux[:-1] ** 2 / exchange(g, eps)) / (g.dx * g.depth.sum())


def half(g):
    # Symmetry reduces matrix cost without changing residence times.
    n = len(g.u) // 2
    assert np.allclose(g.u, g.u[::-1]) and np.allclose(g.depth, g.depth[::-1])
    return replace(g, u=g.u[n:], depth=g.depth[n:], open_fraction=g.open_fraction[n:])
