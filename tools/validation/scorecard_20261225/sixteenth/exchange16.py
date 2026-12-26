"""Apply the archived control and experimental sill alternatives."""

import math
import sys
from unittest.mock import patch

import ebb
import openings
from support import save

from period16 import OLD, source


def rotate(a, s, upper, lower, volume):
    """Exchange a finite volume per metre. Equal and opposite salt changes."""
    if min(a[upper], a[lower], volume) <= 0:
        return
    r = 1 / a[upper] + 1 / a[lower]
    transfer = (s[lower] - s[upper]) * (-math.expm1(-volume * r)) / r
    s[upper] += transfer / a[upper]
    s[lower] -= transfer / a[lower]


def pool(block, dt, mode, scale, diag):
    # East-to-west flow enters a deep pocket below the bridge.
    # Constrain entrainment by both volume and kinetic energy.
    levels = block.levels()
    areas = block.areas()
    salt = block.salinities()
    velocities = block.velocities()
    flows = block.flows()
    for face in [23, 24] if mode.startswith("both") else [24]:
        if face == 24:
            dest = 23
            direction = -1
        else:
            dest = 23
            direction = 1
        z = levels[dest]
        a = areas[dest]
        s = salt[dest]
        before = sum(x * y for x, y in zip(a, s, strict=True))
        v = velocities[face]
        q = flows[face]
        if mode.startswith("return") and sum(q) * direction <= 0:
            continue
        # The flow over the eastern sill arrives mostly in the two upper layers.
        for i in (1, 0):
            if mode.endswith("mid") and i == 0:
                continue
            if mode.endswith("top") and i == 1:
                continue
            source = max(0.0, q[i] * direction)
            if source == 0.0:
                continue
            target = 1 if i == 0 and mode.endswith("step") else 2
            # Energy cost of lifting denser water across the layer separation.
            dz = 0.5 * (z[i] + z[i + 1] - z[target] - z[target + 1])
            cost = 9.81 * 0.00076 * max(0.0, s[target] - s[i]) * max(0.1, dz)
            energy = 0.5 * (v[i] - v[target]) ** 2
            fraction = scale * min(1.0, energy / (cost + 1e-9))
            dv = dt * source * fraction / 2000.0
            rotate(a, s, i, target, dv)
            diag["volume_m3"] += dv * 2000
        after = sum(x * y for x, y in zip(a, s, strict=True))
        err = abs(after - before) / max(before, 1.0)
        assert err < 1e-10
        diag["salt_residual"] = max(err, diag["salt_residual"])
        block.set_cell(dest, a, s)
    diag["calls"] += 1


def run(p, method):
    with patch.object(openings, "source", source):
        if method in ("current", "bottleneck-all", "series-all"):
            return openings.run(p, method)
        mode, n = method.split("-")
        policy, mode = mode.split(".") if "." in mode else ("bottleneck", mode)
        geometry = {
            "open": "current",
            "east": "bottleneck-east",
            "bottleneck": "bottleneck-all",
            "throat": "throat-all",
            "series": "series-all",
        }[policy]
        scale = int(n) / 100.0
        assert 0 <= scale <= 1
        diag = {"calls": 0, "volume_m3": 0.0, "salt_residual": 0.0}
        original = ebb.closure

        def mix(block, dt, *args):
            original(block, dt, *args)
            if scale:
                pool(block, dt, mode, scale, diag)

        with patch.object(ebb, "closure", mix):
            r = openings.run(p, geometry)
        assert not scale or diag["calls"] > 0
        return dict(r, trial=method, entrainment=diag)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [v for v in sys.argv[2:] if v != "trace"] or OLD["bay"]:
        save(f"bay_{method}_{p}", run(p, method))
