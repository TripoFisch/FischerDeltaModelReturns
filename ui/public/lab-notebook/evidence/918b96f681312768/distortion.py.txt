"""Use the phase delay of the receiving channel to generate shallow-water terms."""

import numpy as np

from engine import N, emit, forecast, good
from sky import matrix, project, sky


def research(w, k):
    speed, salt, stats = forecast(w, k)
    d, _ = sky(w)
    v = w["flow"].mean(1)
    keep = good(v)
    A = d["separate"]
    beta = np.linalg.lstsq(A[:N][keep], v[keep], rcond=None)[0]
    terms = (A[:, 1:5] + 1j * A[:, 5:]) * (beta[1:5] - 1j * beta[5:])
    daily = terms[:, 0] + terms[:, 2]
    twice = terms[:, 1] + terms[:, 3]
    x = daily + twice
    np.testing.assert_allclose((x.real + beta[0]), A @ beta, atol=1.0e-12)
    u = x.real + beta[0]
    stress = np.column_stack([u * abs(u), x.imag * abs(x.imag)])
    plus = matrix([daily * twice, twice * twice])[:, 1:]
    beat = matrix([daily * np.conj(twice), daily * daily])[:, 1:]
    rect = np.column_stack([abs(daily) ** 2, abs(twice) ** 2])
    B = d["compound"]
    methods = {
        "compound": B,
        "delayed": np.column_stack([A, plus]),
        "difference": np.column_stack([A, plus, beat, rect]),
        "stress": np.column_stack([B, stress]),
        "local_stress": np.column_stack([A, plus, stress]),
        "all_terms": np.column_stack([A, plus, beat, rect, stress]),
    }
    logs = {}
    for name, M in methods.items():
        speed[name], logs[name] = project(w["flow"], M)
        if salt:
            salt[name], _ = project(w["jump"], M)
    stats["condition"] = logs
    return speed, salt, stats


if __name__ == "__main__":
    emit("distortion", research)
