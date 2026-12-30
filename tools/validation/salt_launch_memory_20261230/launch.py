"""Three short-memory alternatives to a two-week conductivity prediction."""
from pathlib import Path
import sys
import numpy as np

from freeze_shape import freeze, BASE

METHODS = ("offset", "blend", "trim")
TIDE = 12.4206 * 4


def trimmed_mean(v):
    v = np.sort(v[np.isfinite(v)])
    k = len(v) // 10
    return v[k:len(v)-k].mean()


def launch(history, anchor, lag, echo):
    np.testing.assert_allclose(anchor, .5 * (lag + echo), rtol=1.e-10)
    step = np.arange(1, len(anchor) + 1)
    out = {k: anchor.copy() for k in METHODS}
    ok = np.flatnonzero(np.isfinite(history))
    if len(ok) and (age := len(history) - 1 - ok[-1]) <= 1:
        measured = history[ok[-1]]
        predicted = anchor[0] - (age + 1) * (anchor[1] - anchor[0])
        out["offset"] += (measured - predicted) * np.exp(-(age + step) / (TIDE / 2))
        f = np.clip(1 - (age + step) / (TIDE / 4), 0., 1.)
        out["blend"] += f * (measured - anchor)
    z = history[-100:]
    if np.isfinite(z).sum() >= 80:
        out["trim"] += (trimmed_mean(z) - trimmed_mean(anchor[:100])) * np.exp(-step / TIDE)
    return {k: np.maximum(v, 0.) for k, v in out.items()}


if __name__ == "__main__":
    folder = Path(sys.argv[2])
    if sys.argv[1] == "forecast":
        freeze(folder, METHODS, launch)
    elif sys.argv[1] == "score":
        from score_shape import score
        score(folder, folder, BASE + METHODS, Path(__file__).with_name("receipts.json"))
    else:
        raise ValueError("expected forecast or score")
