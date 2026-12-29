"""Transfer heat entering at the inlet through a distribution of ages."""

import numpy as np
from hz_budget import CASES, start, step
from rc_kernel import LOSS, POINTS, WEIGHTS, A, B, convolve, gain


def inlet(q, model, m=14):
    assert model in ("one", "two")
    assert (q > 0).all() and np.isfinite(q).all()
    k = np.arange(m)[None, :, None]
    r = q[:, None, None]

    def piece(lo, hi):
        radius = (hi - lo) / 2
        t = (lo + hi) * 0.5 + radius * POINTS
        u = r * t
        density = (
            r * np.exp(-u)
            if model == "one"
            else r * (np.exp(-u / B) - np.exp(-u / A)) / (B - A)
        )
        return (radius * np.exp(-LOSS * t) * density * (1 - abs(t - k))) @ WEIGHTS

    out = piece(np.maximum(k - 1, 0), k) + piece(k, k + 1)
    assert np.all(out >= 0.0) and np.all(out.sum(1) + gain(q, model) <= 1 + 1e-10)
    return out


def checked():
    q = np.array([0.01, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0])
    d = np.broadcast_to(
        np.array(
            [0.0, 0.0, -3.0, -2.0, 0.0, 0.0, 2.0, 2.0, 2.0, 2.0, -1.0, 0.0, 0.5, -1.0]
        ),
        (len(q), 14),
    )
    report = {}
    for model in ("one", "two"):
        z = inlet(q, model, 512)
        err = abs(z.sum(1) + gain(q, model) - 1)
        assert err.max() < 1e-10
        solution = convolve(z[:, :14], d)
        assert (solution[:, :2] == 0).all()
        fixed = convolve(z[:, :14], np.ones_like(d))
        assert (np.diff(fixed, axis=1) >= 0.0).all()
        assert (convolve(z[:, :14], np.zeros_like(d)) == 0.0).all()
        pars = CASES[model]
        t = np.full_like(q, 15.0)
        x, y, _ = start(t, t, q, pars)
        convergence = {}
        before = 100.0
        for n in (8, 32, 128):
            # The earlier balance takes a constant inlet per invocation.
            # Retain its state and advance each forcing day successively.
            a, b = x, y
            values = []
            residual = 0.0
            for daily in d.T:
                total = np.zeros_like(q)
                for _ in range(n):
                    a, b, e = step(a, b, q, t + daily, t, pars, 1 / n)
                    residual = max(residual, abs(e).max())
                    total += a[:, -1] / n
                values.append(total - t)
            score = abs(np.stack(values, axis=1) - solution).max()
            assert score < before * 0.4 and residual < 1e-10
            before = score
            convergence[str(n)] = {"max_error": score, "residual": residual}
        report[model] = {"stationary_error": err.max(), "finite": convergence}
    return report
