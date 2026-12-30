"""Reapply a fraction of the preceding forecast anomaly at the same hour."""

import numpy as np


def memory(cycle, regional, a):
    x = np.zeros_like(cycle)
    for j in range(8, len(x)):
        x[j] = a * x[j - 8] + regional[j] - regional[j - 8]
    return cycle + x


def predict(w):
    daily = w.past.reshape(7, 96).mean(axis=1)
    d = daily - daily.mean()
    power = d[:-1] @ d[:-1]
    a = np.clip((d[:-1] @ d[1:]) / power, 0, 1) if power > 0 else 0
    np.testing.assert_allclose(
        memory(w.cycle, w.regional, 0.0),
        w.forecast["difference"][:, 0],
        rtol=0,
        atol=1e-10,
    )
    return {
        k: memory(w.cycle, w.regional, r)
        for k, r in (("serial", a), ("whole", 1.0), ("partial", np.exp(-1 / 3)))
    }


if __name__ == "__main__":
    from weather_lock import run

    run("changeaccum", predict)
