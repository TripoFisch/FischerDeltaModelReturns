"""Development-only diagnostic. No access to the two new Rotterdam targets."""

import sys
from unittest.mock import patch

import numpy as np
import wedge
from support import save

import residual
from period16 import OLD


def solve(a, s, h, speed2, dt):
    """Solve the two diffusive fluxes together, eliminating the outside layers."""
    # Same Richardson closure and kinetic energy as wedge.turbulent_transfer.
    # Use actual wetted width A/h in the exchange, not the 10 cm depth
    # floor in a storage term for a layer with much less water.
    total = h.sum(1)
    j = [0, 2]
    dist = 0.5 * (h[:, j] + h[:, 1, None])
    ri = (
        0.00076
        * 9.81
        * np.maximum(0, np.diff(s, axis=1))
        * dist
        / (speed2[:, None] + 0.01)
    )
    k = 0.067 * 0.05 * np.sqrt(speed2)[:, None] * total[:, None] / (1 + 5 * ri) ** 2
    outer = a[:, j]
    mid = a[:, 1, None]
    conductance = (
        dt * k / dist * (1 / h[:, j] + 1 / h[:, 1, None]) * outer * mid / (outer + mid)
    )
    fraction = conductance / (outer + conductance)
    effective = outer * fraction
    out = s.copy()
    out[:, 1] = (a[:, 1] * s[:, 1] + (effective * s[:, j]).sum(1)) / (
        a[:, 1] + effective.sum(1)
    )
    out[:, j] += fraction * (out[:, 1, None] - s[:, j])
    return out


def experiment(p):
    if p not in OLD["nl"]:
        raise ValueError("Development periods only")
    diag = {"count": 0, "error": 0.0}
    original = wedge.turbulent_transfer

    def mix(b, incident, dt, stats):
        z = np.asarray(b.levels())
        h = z[:, :-1] - z[:, 1:]
        ids = np.flatnonzero((h[:, 1] < 0.1) & (h.min(1) > 1.0e-8))
        if len(ids):
            a = np.asarray(b.areas())
            ids = ids[a[ids].min(1) > 1.0e-8]
        if not len(ids):
            return original(b, incident, dt, stats)
        s = np.asarray(b.salinities())[ids]
        owner, face, count = incident
        u = np.asarray(b.velocities())[face]
        energy = (a[owner] * u**2).sum(1) / np.maximum(a[owner].sum(1), 1.0e-12)
        speed2 = np.bincount(owner, energy, minlength=len(a)) / count
        duration = np.broadcast_to(dt, (len(a),))[ids, None]
        coupled = solve(a[ids], s, h[ids], speed2[ids], duration)
        err = abs((a[ids] * (s - coupled)).sum(1)) / np.maximum(
            1.0, (a[ids] * s).sum(1)
        )
        assert (
            max(err) < 1e-10
            and np.all(coupled >= s.min(1)[:, None] - 1e-10)
            and np.all(coupled <= s.max(1)[:, None] + 1e-10)
        )
        diag["count"] += len(ids)
        diag["error"] = max(diag["error"], float(max(err)))
        original(b, incident, dt, stats)
        for i, v in zip(ids, coupled, strict=True):
            b.set_cell(int(i), a[i].tolist(), v.tolist())

    with patch.object(wedge, "turbulent_transfer", mix):
        r = residual.run(p, "ebb-50")
    return dict(r, trial="thin", coupled=diag)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        if p != "trace":
            save(f"columnTest_{p}", experiment(p))
