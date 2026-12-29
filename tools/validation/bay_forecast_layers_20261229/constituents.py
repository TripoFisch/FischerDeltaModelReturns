"""Sensitivity to incomplete temporal resolution and overtides."""

import numpy as np

from engine import ALL, RATES, N, design, emit, forecast, good, layers, memory


def solve(y, rates, penalty):
    A = design(ALL, rates)
    valid = good(y)
    x = A[:N][valid]
    obs = y[valid]
    if penalty:
        omega = np.arange(len(rates)) >= 5
        P = np.eye(x.shape[1])[np.r_[False, omega, omega]]
        x = np.vstack([x, P * np.sqrt(0.05 * valid.sum())])
        obs = np.concatenate([obs, np.zeros((len(P), *obs.shape[1:]))])
    b, _, rank, _ = np.linalg.lstsq(x, obs, rcond=None)
    assert rank == len(b)
    return A[N:] @ b, float(np.linalg.cond(x))


def research(w, k):
    speed, salt, stats = forecast(w, k)
    shallow = np.r_[RATES, np.array([57.423832, 58.984104]) * np.pi / 180]
    higher = np.r_[shallow, 3 * RATES[0], 2 * RATES[0] + RATES[1]]
    cond = {}
    for tag, r, pen in [
        ("principal", RATES[:5], False),
        ("damped", RATES, True),
        ("overtide", shallow, False),
        ("mixed", shallow, True),
        ("friction", higher, True),
    ]:
        x, cond[tag] = solve(w["flow"], r, pen)
        speed[tag] = x
        speed[tag + "_memory"] = layers(x.mean(1), memory(w["flow"], x.mean(1)))
        if salt:
            salt[tag], _ = solve(w["jump"], r, pen)
    a, _ = solve(w["flow"], RATES, False)
    np.testing.assert_allclose(a, speed["lunar"], atol=1e-10)
    stats["condition"] = cond
    return speed, salt, stats


if __name__ == "__main__":
    emit("constituents", research)
