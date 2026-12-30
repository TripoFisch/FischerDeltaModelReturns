"""Retain temperature departures according to a range of pre-issue memory rules."""

import numpy as np
from changeaccum import predict as fixed
from weather_lock import run


def lag(x, stride=1):
    x = np.asarray(x, float) - np.mean(x)
    denom = x[:-stride] @ x[:-stride]
    return np.clip((x[:-stride] @ x[stride:]) / denom, 0, 1) if denom > 0 else 0.0


def forecast(w):
    past = w.past.reshape(7, 96)
    history = past.mean(axis=1)
    regional = w.regional
    dynamic = np.zeros_like(regional)
    for j in range(0, len(regional), 8):
        dynamic[j : j + 8] = lag(history)
        history = np.r_[history[1:], regional[j : j + 8].mean()]
    moving = np.convolve(w.past, np.ones(96) / 96, mode="valid")
    steady = lag(moving, 96)
    hourly = np.array([lag(past[:, j]) for j in range(96)])
    same = hourly[((w.t - w.origin) // 900 - 1) % 96]

    def compose(retention):
        anomaly = np.zeros_like(regional)
        for i in range(8, len(anomaly)):
            anomaly[i] = retention[i] * anomaly[i - 8] + regional[i] - regional[i - 8]
        return 0.5 * (w.forecast["regional"][:, 0] + w.cycle + anomaly)

    direct = fixed(w)["serial"]
    primary = 0.5 * (w.forecast["regional"][:, 0] + direct)
    np.testing.assert_allclose(
        compose(np.full_like(regional, lag(past.mean(axis=1)))),
        primary,
        atol=1e-10,
        rtol=0,
    )
    return {
        "frozen": primary,
        "dynamic": compose(dynamic),
        "rolling": compose(np.full_like(regional, steady)),
        "hourly_lag": compose(same),
    }


if __name__ == "__main__":
    run("changeregime", forecast)
