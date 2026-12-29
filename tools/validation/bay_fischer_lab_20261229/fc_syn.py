"""Conservation, quadrature and numerical spreading controls."""

import fdmr_py as f
import numpy as np
from scipy.stats import invgauss

from fc_fetch import save
from fc_model import half, ideal, integral, native, profile
from fc_strips import moments, shapes, system
from fc_waves import bulk


def integrals():
    u, w, d, s = 0.50, 4.0, 0.2, 0.03
    eps = 0.23 * d * s
    # Choose v so the step discontinuity coincides with grid faces.
    v = 0.25
    controls = profile(u, w, eps, v) | {"parabola": native(u, w, d, s)[0]["river"]}
    rows = {}
    for name, exact in controls.items():
        err = {}
        for n in (20, 40, 80, 160, 320, 640):
            g, _ = ideal(u, w, d, s, n, eps, name, v)
            est = integral(g, eps)
            err[n] = est / exact - 1
        rows[name] = {"limit": exact, "relative_error": err}
        assert abs(err[640]) < 0.0002
    return rows


def long_times():
    u, w, d, s = 0.5, 4.0, 0.2, 0.03
    eps = 0.23 * d * s
    tau = 0.30 * (w / 2) ** 2 / d / s
    out = {}
    for n in (12, 24, 48, 96):
        g, _ = ideal(u, w, d, s, 2 * n, eps)
        theory = integral(g, eps)
        support = []
        for periods in (1, 3, 6, 12, 24, 48):
            length = u * tau * periods
            mass, t, sd = moments(system(half(g), eps), length)
            # Same uniform lateral release rule as the parcel kernel.
            support.append(
                {
                    "T": periods,
                    "mean": t[1, 0],
                    "variance": sd[1, 0] ** 2,
                    "mass": mass[1, 0],
                    "K_from_origin": 0.5 * u**2 * sd[1, 0] ** 2 / t[1, 0],
                }
            )
        a, b = support[-2:]
        K = 0.5 * u**2 * (b["variance"] - a["variance"]) / (b["mean"] - a["mean"])
        assert abs(K / theory - 1) < 1.0e-5
        out[n] = {"rows": support, "K_end": K, "K_grid": theory}
    return out


def upstream():
    # Unit mass in the first cell of a finite-volume upstream scheme.
    # At a constant Courant number the waiting time in each cell is
    # geometric. Its variance gives the standard numerical diffusivity.
    u, length = 0.5, 20.0
    rows = []
    for c in (0.5, 1.0):
        for n in (10, 20, 40, 80):
            dx = length / n
            dt = c * dx / u
            x = np.zeros(n)
            x[0] = 1.0
            tail = []
            for _ in range(8 * n):
                tail.append(c * x[-1])
                x = (1 - c) * x + c * np.r_[0, x[:-1]]
            assert abs(sum(tail) + x.sum() - 1) < 1.0e-12
            t = dt * np.arange(1, len(tail) + 1)
            mean = t @ tail
            K = 0.5 * u**2 * ((t - mean) ** 2 @ tail) / mean
            theory = 0.5 * u * dx * (1 - c)
            assert abs(K - theory) < 1.0e-7
            rows.append(
                {"n": n, "C": c, "K": K, "analytic": theory, "residual": x.sum()}
            )
    return rows


def transit():
    u, w, d, s = 0.5, 4.0, 0.2, 0.03
    L = 5.0
    eps = 0.23 * d * s
    g, _ = ideal(u, w, d, s, 48, eps, "constant")
    data = []
    for _, name, t, p, info in shapes(half(g), [L], eps=eps):
        assert abs(info["mean"] - L / u) < 1.0e-8 and info["sd"] < 1.0e-5
        assert abs(info["sd_offset"]) < 1.0e-6 and info["negative_weight"] < 1.0e-8
        data.append((name, info))
    # Independent density and integrated first-passage moments.
    t = np.arange(0, 100, 0.005)
    D = 0.1
    target = invgauss(2 * D / (u * L), scale=L**2 / (2 * D))
    p = bulk(t, L, u, D, True)
    reference = target.pdf(t)
    mean = np.trapezoid(t * p, t)
    var = np.trapezoid((t - mean) ** 2 * p, t)
    assert abs(mean - target.mean()) < 1.0e-8 and abs(var - target.var()) < 1.0e-8
    assert np.max(abs(p - reference)) < 1.0e-12
    return {
        "constant": data,
        "inverse_gaussian": {
            "mean": mean,
            "variance": var,
            "mass": np.trapezoid(p, t),
            "maximum_density_difference": np.max(abs(p - reference)),
        },
    }


def cutoff():
    # The native implementation tests time at step entry. A final
    # interpolated event may exceed the requested closing instant.
    def arrivals(end):
        return np.array(
            f.reach_arrivals([0.0] * 4096, 1.0, 1.0, 1.0, 0.01, 0.0, 0.25, end, 337)
        )

    events = arrivals(0.901)
    whole = arrivals(4.0)
    assert np.all(np.isfinite(whole))
    assert np.nanmax(events) < 0.901 + 0.25
    return {
        "requested": 0.901,
        "last_step_s": 0.25,
        "after_end": int(np.sum(events > 0.901)),
        "max_time": np.nanmax(events),
        "unresolved": int(np.isnan(events).sum()),
        "whole": len(whole),
    }


if __name__ == "__main__":
    save(
        "synthetic",
        {
            "arithmetic": integrals(),
            "asymptote": long_times(),
            "first_passage": transit(),
            "upwind_control": upstream(),
            "cutoff": cutoff(),
        },
    )
