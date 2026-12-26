"""Conservative restoration of the intermediate layer in returning plumes."""

import sys
from unittest.mock import patch

import numpy as np
import residual
import wedge
from support import save

from period17 import OLD, source


def restore(a, s, minimum, split):
    """Borrow wetted area from adjacent layers, each with its own salt."""
    outer = a[:, [0, 2]]
    deficit = np.maximum(0.0, minimum - a[:, 1])
    demand = deficit[:, None] * np.column_stack((split, 1 - split))
    take = np.minimum(demand, outer * 0.45)
    target = a.copy()
    target[:, [0, 2]] -= take
    target[:, 1] += take.sum(1)
    result = s.copy()
    mass = a[:, 1] * s[:, 1] + (take * s[:, [0, 2]]).sum(1)
    result[:, 1] = np.divide(
        mass, target[:, 1], out=s[:, 1].copy(), where=target[:, 1] > 0
    )
    return target, result


def repair(block, mode, fraction, diag):
    if fraction <= 0:
        return
    a = np.asarray(block.areas())
    total = a.sum(1)
    minimum = fraction * total
    ids = np.flatnonzero((a[:, 1] < minimum) & (a.min(1) > 1e-8))
    if not len(ids):
        return
    x = a[ids]
    s = np.asarray(block.salinities())[ids]
    # No entrainment from dried layers. Leave unstratified cells alone.
    contrast = s[:, 2] - s[:, 0]
    use = contrast > 0.0
    if mode.startswith("fresh"):
        use &= s[:, 0] < 1.0
    if mode.startswith("front"):
        use &= s[:, 2] < 5.0
    ids, x, s = ids[use], x[use], s[use]
    if not len(ids):
        return
    split = np.full(len(x), 0.5)
    if mode.endswith("top"):
        split[:] = 1
    elif mode.endswith("bottom"):
        split[:] = 0
    elif mode.endswith("deep"):
        split[:] = 1 / 3
    elif mode.endswith("iso"):
        split = np.clip((s[:, 2] - s[:, 1]) / (s[:, 2] - s[:, 0]), 0.1, 0.9)
    elif mode.endswith("volume"):
        split = x[:, 0] / (x[:, 0] + x[:, 2])
    b, v = restore(x, s, minimum[ids], split)
    for k, before, after in (("water", x, b), ("salt", x * s, b * v)):
        relative = np.abs(before.sum(1) - after.sum(1)) / np.maximum(1.0, before.sum(1))
        diag[k] = max(diag[k], float(relative.max()))
        assert diag[k] < 1.0e-10
    for i, area, salt in zip(ids, b, v, strict=True):
        block.set_cell(int(i), area.tolist(), salt.tolist())
    diag["updates"] += len(ids)


def run(p, method):
    with patch.object(residual, "source", source):
        if method in ("current", "ebb-50"):
            return residual.run(p, method)
        mode, n = method.split("-")
        fraction = int(n) / 1000.0
        assert 0 <= fraction <= 0.25
        old = wedge.turbulent_transfer
        adjust = residual.adjusted
        diag = {"steps": 0, "updates": 0, "water": 0.0, "salt": 0.0}
        table = {}

        def scale(h, kind, raw):
            mean, length = adjust(h, kind, raw)
            table["length"] = length
            return mean, length

        def mix(block, incident, dt, stats):
            old(block, incident, dt, stats)
            length = table["length"][diag["steps"]]
            diag["steps"] += 1
            if mode.startswith("always"):
                factor = 1.0
            elif mode.startswith("smooth"):
                factor = np.clip((length - 440.0) / 440.0, 0, 1)
            else:
                factor = float(length > 440.0)
            repair(block, mode, fraction * factor, diag)

        with (
            patch.object(wedge, "turbulent_transfer", mix),
            patch.object(residual, "adjusted", scale),
        ):
            r = residual.run(p, "ebb-50")
        assert diag["steps"] == 1440
        return dict(r, trial=method, restoration=diag)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [v for v in sys.argv[2:] if v != "trace"] or OLD["nl"]:
        save(f"nl_{method}_{p}", run(p, method))
