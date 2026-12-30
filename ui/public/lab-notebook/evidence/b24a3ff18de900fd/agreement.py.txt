"""Predeclared disagreement discounts on the slow part of the water forecast."""

from pathlib import Path
import sys
import numpy as np
from clock_scores import HOUR, main
from waves import smooth
from parcels import signals, bounded, verify


def fraction(x, y):
    d = x * x + (x - y) ** 2
    return np.divide(x * x, d, out=np.zeros_like(x), where=d > 0)


def apply(origin, lead, past, held, model, anchor, shifted, *, replay):
    base = replay[3]
    old, _, _ = signals(origin, lead, replay)
    w, details = bounded(old)
    m = smooth(lead, model)
    b = smooth(lead, base)
    x = m - m[0]
    y = b - b[0]
    f = fraction(x, y)
    assert f.min() >= 0.0 and f.max() <= 1.0
    observed = np.clip(1.0 - lead / (25 * HOUR), 0.0, 1.0)

    def change(amount):
        return observed * held + (1.0 - observed) * (anchor + (model - m) + amount)

    def replace(series):
        return base + w * (series - base)

    only = change(x * f)
    smaller = np.where(x * y > 0, np.sign(x) * np.minimum(np.abs(x), np.abs(y)), 0.0)
    initial = replace(change(x))
    np.testing.assert_allclose(
        initial, replace(shifted + (held - shifted) * observed), rtol=0, atol=1.0e-10
    )
    return dict(
        initial=initial,
        discount=replace(only),
        local=only,
        shared=replace(change(smaller)),
        cycle=observed * held + (1.0 - observed) * anchor,
    ), dict(
        weight=float(f.mean()),
        opposite_fraction=float(np.mean(x * y < 0)),
        bounds=details,
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
    main(sys.argv, apply, 25)
