"""Distinguish evidence for shared concentration versus common front motion."""

import numpy as np
from engine import TRAIN, N, good

from clocks import matrices
from reservoir import data
from stage import generation, measures


def shared(a, b):
    return np.sign(a) * min(abs(a), abs(b)) if a * b > 0 else 0.0


def residual(x, A):
    f, m, _, _, s, _ = data(x, A)
    r = x - f[:N]
    return np.array(
        [m, s, (np.nanmean(r[N // 2 :]) - np.nanmean(r[: N // 2])) / 7.0, np.nanmean(x)]
    )


def build(w, k):
    A = matrices(w)[0]
    good_pair = all(good(w[g]).sum() >= 0.8 * N for g in ("west", "east"))
    rise = np.zeros(3)
    avg = np.zeros(3)
    protected = np.zeros(3)
    if good_pair:
        y, z = (residual(w[g], A) for g in ("west", "east"))
        for i in range(3):
            rise[i] = shared(y[i], z[i])
            if rise[i]:
                avg[i] = 0.5 * (y[i] + z[i])
                excess = lambda q, i=i: (
                    np.sign(q[i])
                    * max(0.0, abs(q[i]) - 0.03 * q[-1] / (7.0 if i > 0 else 1.0))
                )
                protected[i] = shared(excess(y), excess(z))
    d = 7.0 * (1 - np.exp(-TRAIN / 24.0 / 7.0))
    changes = {
        "close": rise[0],
        "slope": rise[1] * d,
        "mix": rise[0] + rise[1] * d,
        "halves": rise[0] + rise[2] * d,
        "joint": avg[0] + avg[1] * d,
        "safe": protected[0] + protected[1] * d,
    }
    fields = {}
    ratio = 1.0
    base_range = np.nanstd(w["bottom"])
    for f, x in measures(w).items():
        if f not in ("lower", "upper"):
            continue
        fit = data(x, A)[0][N:]
        ratio = np.clip(np.nanstd(x) / max(base_range, 1.0), 0.0, 2.0)
        fields[f] = {}
        for name, incr in changes.items():
            fields[f][name] = np.clip(fit + incr, 1.0, 60000.0)
            fields[f][name + "_move"] = np.clip(fit + incr * ratio, 1.0, 60000.0)
    if "upper" in fields:
        fields["delta"] = {
            t: x - fields["upper"][t] for t, x in fields["lower"].items()
        }
        fields["mid"] = {
            t: 0.5 * (x + fields["upper"][t]) for t, x in fields["lower"].items()
        }
    return fields, {
        "pair": good_pair,
        "rise": rise.tolist(),
        "avg": avg.tolist(),
        "protected": protected.tolist(),
        "ratio": ratio,
    }


if __name__ == "__main__":
    generation("coherence", build)
