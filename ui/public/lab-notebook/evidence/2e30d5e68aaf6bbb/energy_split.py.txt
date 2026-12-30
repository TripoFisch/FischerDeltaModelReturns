"""Split the energy source and dissipation around conservative advection."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import plume
from plume import survival


def propagate(
    energy,
    old,
    new,
    area,
    watts,
    port_left,
    port_right,
    first,
    last,
    dt,
    reverse_clock=None,
    factor=1,
):
    """Volumes in cubic metres and outward-only port fluxes in cubic metres per second."""
    outgoing = port_left + port_right
    small = np.minimum(old, new)
    if (
        np.any(small < 0)
        or np.any((small == 0) & (outgoing > 0))
        or np.any(energy < 0)
        or np.any(port_left < 0)
        or np.any(port_right < 0)
        or np.any(watts < 0)
    ):
        raise ValueError("Nonphysical energy input")
    demand = np.divide(dt * outgoing, small, out=np.zeros_like(energy), where=small > 0)
    n = factor * max(1, int(np.ceil(demand.max() / 0.8)))
    if n > 1000:
        raise ValueError("Unresolved energy flux")
    sub = dt / n
    boundary = 0.0
    total = np.zeros_like(energy)
    initial = energy.sum() + dt * watts.sum()
    for k in range(n):
        volume = old + (new - old) * (k / n)
        stage = energy + 0.5 * sub * watts
        energy = stage * survival(stage, volume, area, 0.5 * sub, reverse_clock)
        total += stage - energy
        # Advect a single fraction of the initial store before splitting it
        # across both faces. Divide then multiply can overspend a trace.
        share = np.divide(
            sub * outgoing, volume, out=np.zeros_like(energy), where=volume > 0
        )
        if np.any(share > 1):
            raise ValueError("Outgoing water exceeds volume")
        moved = energy * share
        left = np.divide(
            port_left, outgoing, out=np.zeros_like(energy), where=outgoing > 0
        )
        back = moved * left
        onward = moved - back
        carried = energy - moved
        boundary += back[first].sum() + onward[last].sum()
        back[first] = 0.0
        onward[last] = 0.0
        carried[1:] += onward[:-1]
        carried[:-1] += back[1:]
        before = carried + 0.5 * watts * sub
        after = old + (new - old) * ((k + 1) / n)
        energy = before * survival(before, after, area, 0.5 * sub, reverse_clock)
        total += before - energy
    error = abs(initial - boundary - energy.sum() - total.sum()) / max(initial, 1.0)
    if (
        error > 1e-9
        or np.any(energy < 0)
        or np.any(total < 0)
        or not np.isfinite(energy + total).all()
    ):
        raise ValueError("Energy imbalance")
    return energy, total, boundary, error, n


MODES = ("both", "zero", "driftBed", "driftLift", "fineBed", "fineLift")

if __name__ == "__main__":
    with (
        patch.object(plume, "propagate", propagate),
        patch.object(plume, "MODES", MODES),
    ):
        plume.run(*map(Path, sys.argv[1:4]), sys.argv[4])
