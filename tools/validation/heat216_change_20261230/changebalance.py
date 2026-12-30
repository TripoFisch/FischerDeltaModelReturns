"""Reconcile levels and increments on a complete precomputed trajectory."""

import numpy as np
from changecross import predictions as crossing
from thermal_point import DAY, Unsupported
from trial import Experiment, Forecast

MODES = ("daily", "continuous", "majority")


def bridge(level, shape, stride=DAY, strength=1.0):
    """Minimize ||x-L||² + strength ||D(x-S)||², x[0]=L[0], at spacing stride."""
    level = np.asarray(level, float)
    shape = np.asarray(shape, float)
    n = len(level)
    if (
        n <= stride
        or not 0 < stride
        or shape.shape != level.shape
        or level.ndim != 1
        or not np.isfinite(level).all()
        or not np.isfinite(shape).all()
        or not np.isfinite(strength)
        or strength < 0
    ):
        raise Unsupported("Both complete and finite input curves are required")
    # y = x-S. Each clock hour is a separate chain. The first chain has
    # a fixed first sample. The other ends are natural variational boundaries.
    target = level - shape
    main = np.ones(n)
    main[stride:] += strength
    main[:-stride] += strength
    rhs = target.copy()
    main[0] = 1.0
    rhs[stride] += strength * target[0]
    for j in range(stride + 1, n):
        q = strength / main[j - stride]
        main[j] -= strength * q
        rhs[j] += q * rhs[j - stride]
    x = rhs / main
    for j in range(n - stride - 1, 0, -1):
        x[j] += strength * x[j + stride] / main[j]
    residual = x - target
    delta = strength * (x[stride:] - x[:-stride])
    residual[stride:] += delta
    residual[:-stride] -= delta
    if abs(x[0] - target[0]) > 1e-11 or max(abs(residual[1:])) > 1e-8:
        raise Unsupported("Daily-change balance failed closure check")
    return shape + x


def predictions(z):
    side = crossing(z)["median"]
    primary = Forecast(z.original.forecast, z.original.water)

    def route(v, step):
        return Forecast(
            bridge(z.paired, v.reading, step, (DAY / step) ** 2),
            bridge(z.matched, v.water, step, (DAY / step) ** 2),
        )

    return {
        "daily": route(primary, DAY),
        "continuous": route(primary, 1),
        "majority": route(side, DAY),
    }


STUDY = Experiment("changebalance", MODES, predictions)
if __name__ == "__main__":
    from history_lock import run

    run([STUDY])
