"""Equal blend of locally distorted astronomical and seven-frequency tides."""

import numpy as np
from bay_forecast_layers_20261229.hybrid import research as previous
from engine import ALL, N, average, design, fit, good, last
from sky import matrix, project, sky

from stage import generation, measures


def matrices(w):
    u = w["flow"].mean(1)

    def terms(a, one, two):
        z = (a.shape[1] - 1) // 2
        keep = good(u)
        beta = np.linalg.lstsq(a[:N][keep], u[keep], rcond=None)[0]
        waves = (a[:, 1 : z + 1] + 1j * a[:, 1 + z :]) * (
            beta[1 : z + 1] - 1j * beta[z + 1 :]
        )
        daily = waves[:, one].sum(1)
        twice = waves[:, two].sum(1)
        x = beta[0] + waves.real.sum(1)
        v = waves.imag.sum(1)
        np.testing.assert_allclose(x, a @ beta, atol=1.0e-12)
        products = matrix([daily * twice, twice**2])[:, 1:]
        return np.column_stack([a, products, x * abs(x), v * abs(v)])

    return terms(sky(w)[0]["separate"], [0, 2], [1, 3]), terms(
        design(ALL), [2, 3, 6], [0, 1, 5]
    )


def entire(A, y):
    ok = good(y)
    b, _, rank, _ = np.linalg.lstsq(A[:N][ok], y[ok], rcond=None)
    assert rank == A.shape[1]
    return A @ b


def research(w, k):
    fields = {}
    v, s, _ = previous(w, k)
    ma, mh = matrices(w)
    for f, y in measures(w).items():
        a, _ = project(y, ma)
        b, _ = project(y, mh)
        fields[f] = {
            "hold": last(y),
            "mean": average(y),
            "lunar": fit(y),
            "local_stress": a,
            "old_local": b,
            "clocks": 0.5 * (a + b),
        }
    fields["velocity"].update(state=v["state"], both=v["both"])
    if "delta" in fields:
        fields["delta"].update(shift=s["shift"])
    checks = {
        "astro": float(np.linalg.cond(ma[:N])),
        "seven": float(np.linalg.cond(mh[:N])),
    }
    np.testing.assert_allclose(
        v["local_stress"],
        fields["velocity"]["local_stress"],
        atol=1.0e-10,
        rtol=1.0e-10,
    )
    return fields, checks


if __name__ == "__main__":
    generation("clocks", research)
