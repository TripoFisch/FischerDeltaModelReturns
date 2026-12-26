"""Western crossing tests using the survey and eastern entrainment closure."""

import sys
from unittest.mock import patch

import exchange16
import numpy as np
import openings
from support import save

from period17 import OLD, source


def build(policy):
    # Keep the neck on the east and vary only the upstream restrictions
    # to its west. Numbered policies omit other western openings.
    tables = openings.tables("bottleneck-east")
    if policy.startswith(("deep", "bed", "flank", "crest")):
        # Use the measured western openings in the deep channel. The upper
        # wet width can include lateral water outside the surveyed throat.
        key, depth = policy.split(".")
        for j, (levels, width) in openings.tables("bottleneck-west").items():
            if key == "flank" and j != 22:
                continue
            h = -float(depth)
            if key == "crest":
                h = levels[0] + 0.25
            if h >= levels[-1]:
                raise ValueError
            # Release the survey cap above this elevation. A width much
            # larger than the cell ensures adjacent cell geometry binds.
            z = [x for x in levels if x <= h]
            w = width[: len(z)]
            if not z:
                continue
            if z[-1] < h:
                z.append(h)
                w.append(float(np.interp(h, levels, width)))
            if key == "bed":
                h = z[-1]
                z.extend(x for x in levels if x > h)
                ref = openings.tables("mean-west")[j]
                w.extend(np.interp([x for x in levels if x > h], *ref).tolist())
            else:
                z.extend([h + 0.01, 10.0])
                w.extend([1.0e6, 1.0e6])
            tables[j] = [z, w]
        return tables
    if policy == "free":
        return tables
    if policy.startswith("only"):
        full = openings.tables("bottleneck-west")
        tables.update({i: full[i] for i in full if str(i - 20) in policy[4:]})
    else:
        tables.update(openings.tables(policy + "-west"))
    return tables


def scour(block, dt, face, direction, volume, diag):
    """Test the return jet descending from cell 22 into either deep pocket."""
    dest = face - 1 if direction < 0 else face
    z, a, s, u, q = (
        f()[idx]
        for f, idx in (
            (block.levels, dest),
            (block.areas, dest),
            (block.salinities, dest),
            (block.velocities, face),
            (block.flows, face),
        )
    )
    initial = sum(x * y for x, y in zip(a, s, strict=True))
    for i in (1, 0):
        inflow = max(0.0, q[i] * direction)
        if inflow == 0:
            continue
        height = 0.5 * (z[i] + z[i + 1] - z[2] - z[3])
        work = 9.81 * 0.00076 * max(0.0, s[2] - s[i]) * max(0.1, height)
        fraction = min(1.0, 0.5 * (u[i] - u[2]) ** 2 / (work + 1.0e-9))
        dv = volume * dt * inflow * fraction
        exchange16.rotate(a, s, i, 2, dv / 2000)
        diag["western_m3"] = diag.get("western_m3", 0.0) + dv
    residual = abs(initial - sum(x * y for x, y in zip(a, s, strict=True))) / max(
        1.0, initial
    )
    assert residual < 1.0e-10
    diag["salt_residual"] = max(diag["salt_residual"], residual)
    block.set_cell(dest, a, s)


def run(p, method):
    with patch.object(exchange16, "source", source):
        if method in ("current", "jet-100", "jet-0", "bottleneck-all"):
            return exchange16.run(p, method)
        policy, n = method.split("-")
        policy, _, side = policy.partition("+")
        tables = build(policy)
        east = exchange16.pool

        def pool(block, dt, mode, scale, diag):
            east(block, dt, mode, scale, diag)
            if side in ("ebb", "both"):
                scour(block, dt, 22, -1, int(n) / 100, diag)
            if side in ("flood", "both"):
                scour(block, dt, 23, 1, int(n) / 100, diag)

        with (
            patch.object(openings, "tables", return_value=tables),
            patch.object(exchange16, "pool", pool),
        ):
            r = exchange16.run(p, "jet-100" if side else "jet-" + n)
        return dict(r, trial=method)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [v for v in sys.argv[2:] if v != "trace"] or OLD["bay"]:
        save(f"bay_{method}_{p}", run(p, method))
