"""Exercise the native output clock with static and varying prescribed levels."""

import json
from datetime import date
from pathlib import Path

import fdmr_py
import numpy as np
from fdmr_plugins.flooded.ground import load

ROOT = Path(__file__).resolve().parents[3]


def evaluate(block, forcing, every):
    spec = list(block.spec())
    spec[5] = [(0, f, c) for _, f, c in spec[5]]
    start = 1.4
    steps = 29
    t = np.arange(1, steps + 1)
    level = start + forcing * np.sin(2 * np.pi * t / 17)
    before = [1, [], [], [], [tuple(spec)], ([start], [], [[start]]), 300.0, steps]
    after = [0.6, 1e-6, [(0, level.tolist())], [], []]
    z, q, e, p = fdmr_py.saint_venant_run(*before, every, *after, points=True)
    run = fdmr_py.SaintVenant(*before, *after)
    rows = []
    for _ in t:
        run.step([], [])
        rows.append(run.elements())
    idx = np.arange(every, steps + 1, every) - 1
    assert len(z) == len(e) == len(q) == len(idx) and len(p) == len(idx) + 1
    delta = np.abs(np.array(rows)[idx] - np.array(e))
    assert np.max(delta) < 1e-7
    assert np.max(np.abs(np.array(z).ravel() - level[idx])) < 1e-7
    shifted = abs(np.array(e)[1:] - np.array(rows)[idx[:-1]])
    return {
        "step_s": 300,
        "every": every,
        "steps": steps,
        "outputs": [len(x) for x in (z, q, e, p)],
        "amplitude_m": forcing,
        "max_correct": float(delta.max()),
        "if_skip_one_storage_m3": float(shifted[:, -1].max()),
        "if_skip_one_flow_m3s": float(
            abs(
                (np.array(e)[1:, :-1] - np.array(rows)[idx[:-1], :-1]).sum(axis=1)
            ).max()
        ),
    }


if __name__ == "__main__":
    data = {
        name: [evaluate(b, f, e) for f in [0.0, 0.6] for e in [3, 12]]
        for name, b in load(ROOT / "regions/sf-bay-delta", None, date(2025, 1, 20))
        if name in {"mccormack_williamson", "new_hope"}
    }
    assert len(data) == 2
    print(json.dumps(data, indent=1))
