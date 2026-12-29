"""Use intake paths rather than a remote lower probe as salt supply."""

import numpy as np
from analog import analog
from engine import N, good
from sky import bodies, matrix

from clocks import matrices
from reservoir import data
from stage import generation, measures


def motion(w):
    # Generate 50 quarter hours before and after the two fortnights.
    t = w["t"][0] + np.arange(-50, 2 * N + 50) * 15
    (m1, m2), (s1, s2), _ = bodies(t)
    A = matrix([m1, m2, s1, s2])
    X = w["flow"]
    ok = good(X)

    def fit(M, y):
        return np.linalg.lstsq(M[50 : N + 50][ok], y[ok], rcond=None)[0]

    b = fit(A, X.mean(1))
    waves = (A[:, 1:5] + 1j * A[:, 5:]) * (b[1:5] - 1j * b[5:])
    daily = waves[:, 0] + waves[:, 2]
    twice = waves[:, 1] + waves[:, 3]
    u = A @ b
    v = waves.sum(1).imag
    G = np.column_stack(
        [A, matrix([daily * twice, twice**2])[:, 1:], u * abs(u), v * abs(v)]
    )
    np.testing.assert_allclose(G[50:-50], matrices(w)[0], atol=1e-9)
    return G @ fit(G, X)


def position(u):
    x = 900.0 * (np.cumsum(u) - 0.5 * u)
    p = x[50:-50] - np.convolve(x, np.ones(101) / 101.0, "valid")
    memory = np.zeros(len(u))
    for i in range(1, len(u)):
        memory[i] = np.exp(-0.25 / 12.420601) * memory[i - 1] + 900.0 * u[i]

    def span(n):
        return np.convolve(abs(u), np.ones(n) * 900.0, "valid")[51 - n : -50]

    return np.column_stack([p, u[50:-50], span(12), span(48), memory[50:-50]])


def curve(p, x, split=False):
    def fit(allowed):
        mask = good(x) & allowed[:N]
        order = np.argsort(p[:N][mask, 0])
        values = x[mask][order]
        blocks = []
        for a in values:
            blocks.append((a, 1))
            while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
                b, n = blocks.pop()
                c, m = blocks.pop()
                blocks.append(((n * b + m * c) / (n + m), n + m))
        assert blocks
        fit = np.concatenate([np.full(n, a) for a, n in blocks])
        assert np.all(np.diff(fit) >= 0)
        np.testing.assert_allclose(fit.mean(), values.mean())
        return np.interp(p[N:, 0], p[:N, 0][mask][order], fit)

    value = fit(np.ones(2 * N, bool))
    if split:
        for q in [p[:, 1] > 0, p[:, 1] <= 0]:
            if (q[:N] & good(x)).sum() >= 48:
                value = np.where(q[N:], fit(q), value)
    return value


def build(w, k):
    x = motion(w)
    pos = position(x.mean(1))
    A = matrices(w)[0]
    fields, info = {}, {}
    for f, y in measures(w).items():
        if f not in ("lower", "upper"):
            continue
        q = position(x[:, int(f == "upper")])
        plain = curve(q, y)
        turns = curve(q, y, True)
        bulk = curve(pos, y)
        local, _, n = analog(q[:, :4], y)
        decay, _, _ = analog(q[:, [1, 2, 3, 4]], y)
        shift = data(y, A)[3]
        info[f] = {"excursion_m": float(np.ptp(q[:, 0])), "days": n, "shift": shift}
        arms = {
            "single": plain,
            "turns": turns,
            "bulk": bulk,
            "neighbors": local,
            "memory": decay,
        }
        fields[f] = {
            **arms,
            **{
                tag + "_level": np.clip(p + shift, 1.0, 60000.0)
                for tag, p in arms.items()
            },
        }
    if "upper" in fields:
        fields["delta"] = {
            t: a - fields["upper"][t] for t, a in fields["lower"].items()
        }
        fields["mid"] = {
            t: 0.5 * (a + fields["upper"][t]) for t, a in fields["lower"].items()
        }
    return fields, info


if __name__ == "__main__":
    generation("translation", build)
