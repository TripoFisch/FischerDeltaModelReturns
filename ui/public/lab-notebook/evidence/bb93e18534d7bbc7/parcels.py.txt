"""Local forecast mixtures using earlier water and heat transport sensitivities."""

import json
from pathlib import Path
import sys
import numpy as np
from clock_scores import main, HERE, SITES
from handoff import apply as connect
from summarize import report as reproduce

CONTROL = HERE.parent / "delta_water_tags_20261230" / "water.json"


def bounded(x):
    assert np.isfinite(x).all() and x.min() >= -0.01 and x.max() <= 1.01
    y = np.clip(x, 0.0, 1.0)
    return y, dict(
        low=float(x.min()),
        high=float(x.max()),
        clipped=int(np.sum(x != y)),
        week_two=float(np.mean(y[7 * 96 :])),
    )


def signals(origin, lead, replay):
    key, root, j, base = replay
    with np.load(root / "tags" / (key + ".npz")) as f:
        assert tuple(f["sites"]) == tuple(SITES)
        n = len(lead)
        np.testing.assert_array_equal(f["times"][:n], origin + lead)
        np.testing.assert_array_equal(f["control"][:n, j], base)
        old = f["initial"][:n, j]
        water = 1.0 - f["other"][:n, j]
        impulse = (f["plus"][:n, j] - f["minus"][:n, j]) * 0.5
    return old, water, impulse


def apply(origin, lead, past, held, model, anchor, shifted, *, replay):
    base = replay[3]
    arms, _ = connect(origin, lead, past, held, model, anchor, shifted)
    linear = arms["linear"]
    old, water, impulse = signals(origin, lead, replay)
    out, info = dict(linear=linear), {}
    for n, a, reference in (
        ("initial", old, base),
        ("weather", old, model),
        ("fresh", water, base),
        ("thermal", impulse, base),
    ):
        w, info[n] = bounded(a)
        out[n] = reference + (linear - reference) * w
    return out, dict(weights=info)


def verify(root):
    assert reproduce(root / "tags") == json.loads(CONTROL.read_bytes())


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
    main(sys.argv, apply, 25)
