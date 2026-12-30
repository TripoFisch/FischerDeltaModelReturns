"""Separate synoptic mean from the diurnal heating cycle in forecast air."""

import numpy as np


def slow(x):
    weight = np.r_[0.5, np.ones(7), 0.5] / 8
    return np.pad(np.convolve(x, weight, mode="valid"), (4, 4), mode="edge")


def predict(w):
    base = slow(w.regional)
    old = w.past.reshape(7, 96).mean(axis=0)
    local = w.cycle - old.mean()
    forecast = w.regional - base
    rms = np.sqrt(np.maximum(0.0, slow(w.regional**2) - base**2))
    gain = np.divide(old.std(), rms, out=np.zeros_like(rms), where=rms > 1e-6)
    scaled = np.where(rms > 1e-6, gain * forecast, local)
    return {
        "hourly": w.join(base + local),
        "middle": w.join(base + 0.5 * (local + forecast)),
        "scaled": w.join(base + scaled),
    }


if __name__ == "__main__":
    from weather_lock import run

    run("changecycle", predict)
