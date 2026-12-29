"""Two-layer drag balance at fixed observed section mean.

Each layer spans half the sampled thickness. No discharge or pressure
observations are inferred from the profiles. The fitted forcing is a residual.
"""

import numpy as np

from observation import check, finish, get
from observed import finite
from outlook import harmonic
from windows import campaigns, clock_summary, local, pair, score, tendency, usable


def fit_stress(t, x, H, kind):
    # Use integrated signed bottom work and mixing over consecutive samples.
    # Estimate one constant residual for each grid point without seeing test data.
    u = x.mean(1)
    d = 0.5 * (x[:, 0] - x[:, 1])
    dt = np.diff(t) * 60
    ok = finite(x)
    good = ok[1:] & ok[:-1]
    y = np.diff(d)[good]
    lower = x[:, 0]
    quadratic = lower * abs(lower) / H

    # Trapezoid quadrature avoids amplifying one-sample endpoint noise.
    def avg(a):
        return (0.5 * (a[:-1] + a[1:]) * dt)[good]

    shifts = avg(quadratic)
    dt_ok = dt[good]
    if kind == "variable":
        mixes = (0.002, 0.005, 0.01, 0.02, 0.04)
        mixing = avg(np.hypot(u, 0.05) * d / H)
    else:
        mixes = tuple(1 / a for a in (600, 1200, 2400, 4800, 9600))
        mixing = avg(d)
    choices = []
    for cd in (0.001, 0.0025, 0.005):
        for rate in mixes:
            diff = y + cd * shifts + rate * mixing
            const = (diff @ dt_ok) / (dt_ok @ dt_ok) if kind != "unforced" else 0.0
            cost = np.mean((diff - dt_ok * const) ** 2)
            choices.append((float(cost), cd, rate, const))
    cost, cd, k, g = min(choices)
    return {
        "training_tendency_mse": cost,
        "cd": cd,
        "mixing": k,
        "residual_m_s2": g,
        "variable": kind == "variable",
        "n_fit": int(good.sum()),
    }


def integrate(t, u, H, s):
    # A*y + B*y*abs(y) = R has one signed root. Here y is lower velocity.
    # Use the rationalized small-B form. Reset the shear at every gap.
    out = np.full(len(t), np.nan)
    err = 0
    work = 0
    resets = 0
    start = None
    for i, speed in enumerate(u):
        if not np.isfinite(speed):
            start = None
            continue
        if start is None:
            start = t[i]
            previous = 0.0
            resets += 1
            continue
        dt = (t[i] - t[i - 1]) * 60
        lam = s["mixing"] * (np.hypot(speed, 0.05) / H if s["variable"] else 1.0)
        A = 1 + dt * lam
        B = dt * s["cd"] / H
        R = previous + dt * s["residual_m_s2"] + A * speed
        y = 2 * R / (A + np.sqrt(A * A + 4 * B * abs(R)))
        delta = y - speed
        err = max(
            err,
            abs(
                delta
                - previous
                + dt * (lam * delta + s["cd"] * y * abs(y) / H - s["residual_m_s2"])
            ),
        )
        work = max(work, -s["cd"] * y**2 * abs(y) / H - lam * delta**2)
        previous = delta
        if t[i] - start >= 60:
            out[i] = delta
    assert err < 1e-12 and work <= 0
    return out, {"momentum_residual_m_s": err, "positive_work": work, "resets": resets}


def simulate(q):
    H = q["height_m"]
    t, x = q["fit"]
    test, actual = q["test"]
    u = actual.mean(1)
    mat, _ = tendency(test, actual)
    first = local(t, x)
    roe = np.array(get("exchange")["coefficients"]["residual"][:3])
    a, _ = harmonic(t - t[0])
    b, _ = harmonic(test - t[0])
    ok = finite(x)
    fit = np.linalg.lstsq(a[ok], 0.5 * (x[ok, 0] - x[ok, 1]), rcond=None)[0]
    alternatives = {
        "mean": np.zeros(len(u)),
        "roe": mat @ roe,
        "local": mat @ first,
        "tidal": b @ fit,
    }
    audit = {}
    for arm in ("unforced", "constant", "variable"):
        par = fit_stress(t, x, H, arm)
        d, debug = integrate(test, u, H, par)
        alternatives[arm] = d
        audit[arm] = {**par, **debug}
    keep = np.isfinite(alternatives["constant"])
    for key, d in alternatives.items():
        assert np.isfinite(d[keep]).all()
        assert np.isfinite(u[keep]).all()
        if key in audit:
            assert np.array_equal(keep, np.isfinite(d))
    trial = {k: pair(u, d) for k, d in alternatives.items()}
    obs = np.where(keep[:, None], actual, np.nan)
    for a in trial.values():
        a[~keep] = np.nan
    r = score(test, obs, trial, "mean", u)
    r.update(balance=audit, first_fortnight_local=first.tolist())
    return r


if __name__ == "__main__":
    check("drag")
    rows = {}
    for k, q in campaigns():
        a = clock_summary(q)
        if usable(q):
            a["score"] = simulate(q)
        rows[k] = a
    finish("drag", sites=rows)
