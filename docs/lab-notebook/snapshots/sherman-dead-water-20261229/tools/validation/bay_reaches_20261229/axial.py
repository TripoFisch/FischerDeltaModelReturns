"""Conservative exchange of storage between the transverse and axial routes.

A parallel section is the sum of the two widths and perimeters at every
level knot. Length factors preserve the full stage-volume curve. Fractions
are width-screening bounds, never fits to the measurements.
"""

from pathlib import Path
import os, sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.dsm2 import shadow_transport as shadow
from fdmr_plugins.tidal_network import _section_at
from resistance_hypothesis import area_at
from sherman import save
from strip_trial import launch

WIDEN = {"unchanged": 0.0, "narrowlake": 0.35, "widelake": 0.80}
KNOTS = np.linspace(-2, 4, 121)


def scaled(sec, k):
    assert 0 < k
    z, w, p = sec
    return list(z), (np.asarray(w) * k).tolist(), (np.asarray(p) * k).tolist()


def add(sec, part):
    levels = sorted(set(sec[0]) | set(part[0]))
    # Every section begins with zero width at its own bed.
    assert sec[1][0] == part[1][0] == 0
    return (
        levels,
        *[
            np.add(a, b).tolist()
            for a, b in zip(
                _section_at(sec, levels), _section_at(part, levels), strict=True
            )
        ],
    )


def sections(net, j):
    u, v, l, n, s = net.channels[j]
    assert len(s) == 2 and len(net.midpoints[j]) == 1
    return s[0], net.midpoints[j][0], s[1]


def set_sections(net, j, new):
    u, v, l, n, _ = net.channels[j]
    net.channels[j] = (u, v, l, n, [new[0], new[2]])
    net.midpoints[j] = [new[1]]


def storage(parts, length, z):
    return length * (
        np.array([0.25, 0.5, 0.25]) @ np.asarray([area_at(s, z) for s in parts])
    )


def check(original, length, new, lnew, remaining, f):
    ref = storage(original, length, KNOTS)
    delta = storage(remaining, length, KNOTS) + storage(new, lnew, KNOTS) - ref
    err = abs(delta).max() / ref.max()
    assert err < 1e-12
    return err


def widen(net, h, arm):
    f = WIDEN[arm]
    x, y = (net.channel_ids.index(k) for k in (297, 281))
    a, b = sections(net, x), sections(net, y)
    lx, ly = net.channels[x][2], net.channels[y][2]
    proof = dict(transfer=f)
    if not f:
        return proof
    remaining = [scaled(s, 1 - f) for s in a]
    part = [scaled(s, f * lx / ly) for s in a]
    combined = [add(d, m) for d, m in zip(b, part, strict=True)]
    proof["storage_error"] = check(a, lx, part, ly, remaining, f)
    common = storage(b, ly, KNOTS) + storage(part, ly, KNOTS)
    np.testing.assert_allclose(
        storage(combined, ly, KNOTS), common, rtol=1e-12, atol=1e-7
    )
    proof["storage_combined"] = float(
        np.max(abs(storage(combined, ly, KNOTS) - common))
    )
    set_sections(net, x, remaining)
    set_sections(net, y, combined)
    return proof


def transfer_mass(block, grid, donor, receiver, f):
    """Move the same share of each donor cell's salt as of its water.
    The release transfer places all old 297 salt on its remaining strip.
    Redistribute by the fraction of width, not by changed concentration.
    """

    def cells(number):
        k = grid.channel_ids.index(number)
        return slice(grid.net.first[k], grid.net.last[k] + 1)

    a, b = cells(donor), cells(receiver)
    before = block.mass()
    mass = np.array(block.c[a] * block.v[a], dtype=float)
    n = len(block.c[b])
    faces = np.linspace(0, len(mass), n + 1)
    carried = np.diff(
        np.interp(faces, np.arange(len(mass) + 1), np.r_[0.0, mass.cumsum()])
    )
    block.c[a] *= 1 - f
    block.c[b] += f * carried / block.v[b]
    error = (block.mass() - before) / before
    assert abs(error) < 1e-12 and np.isfinite(block.c).all() and block.c.min() >= 0
    return dict(total=before, relative_error=error, transferred=f * mass.sum())


def launch_wide(case, arm):
    original = shadow.transfer
    notes = {}

    def restart(base, warm, grid, water, joins):
        block, proof = original(base, warm, grid, water, joins)
        notes.update(transfer_mass(block, grid, 297, 281, WIDEN[arm]))
        return block, proof

    with patch.object(shadow, "transfer", restart):
        launch(case, arm, widen)
    assert notes
    save(f"{case}-{arm}-inventory.json", notes)


if __name__ == "__main__":
    launch_wide(*sys.argv[1:])
