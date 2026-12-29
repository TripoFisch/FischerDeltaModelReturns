"""One-way storage sensitivity with terrain-defined connectivity and a finite neck.

The mobile surface stops at the highest connection needed to reach each
pixel. Water below that elevation remains trapped under this end member.
This avoids instant drainage of depressions when a saddle closes.
"""

import numpy as np, json
from scipy.ndimage import label
from sherman import SCR, HERE
from tide_gate import profile
from region_review import csv_rows, CASES
from scipy.optimize import brentq


def capacity():
    z, t, rc, bins, centers, marks, both, poly = profile()
    a, b = json.loads((HERE / "dutch-mouth.json").read_text())["portal_m"]
    c, r = (~t) * (a, b)
    zone = bins["west"]
    iy, ix = np.where(zone)
    i = slice(iy.min(), iy.max() + 1)
    j = slice(ix.min(), ix.max() + 1)
    bed = z[i, j]
    mask = zone[i, j]
    root = (int(r) - iy.min(), int(c) - ix.min())
    assert mask[root]
    onset = np.full(bed.shape, np.inf)
    ref = json.loads((HERE / "dutch-lidar-connected.json").read_text())
    levels = np.arange(-5, 28) * 0.1
    rows = []
    for k, h in enumerate(levels):
        ids, n = label((bed <= h) & mask)
        chosen = ids[root]
        linked = (ids == chosen) & (chosen > 0)
        # The actual ground remains the minimum elevation. Rounding the
        # connection level upward by at most 10 cm is conservative.
        onset[linked] = np.minimum(onset[linked], h)
        last = next(
            p["west"]
            for p in ref["steps"]
            if p["adjacency"] == 4 and abs(p["stage_m"] - h) < 1e-4
        )
        water = 4 * float((h - bed[linked]).sum())
        active = 4 * float(np.maximum(0, h - onset).sum())
        assert 0 <= active <= water + 1.0e-6
        rows.append(
            dict(
                stage=h,
                ground_m2=last["area_m2"],
                ground_m3=last["volume_above_surface_m3"],
                linked_m2=int(linked.sum()) * 4,
                linked_m3=water,
                mobile_m3=active,
            )
        )
    csv_rows("capacity", rows)
    return (
        levels,
        np.array([r["mobile_m3"] for r in rows]),
        np.array([r["ground_m3"] for r in rows]),
    )


def solve(h, width, sill, loss):
    z, storage = loss
    # Manning closure and a separate free-orifice bound. Neither supplies
    # an invert below the measured water surface. Coefficient 0.035 is a
    # diagnostic, consistent with the ground block. SI throughout.
    interp = lambda a: np.interp(a, z, storage)
    now = h[0]
    levels = [now]
    rates = [0.0]
    first = interp(now)
    record = json.loads((HERE / "dutch-mouth.json").read_text())
    length = record["omitted_connector_m"]
    for outer in h[1:]:

        def rate(nextlevel):
            H = max(0, max(outer, nextlevel) - sill)
            gap = abs(outer - nextlevel)
            reach = width * H
            if not reach:
                return 0.0
            radius = reach / (width + 2 * H)
            free = reach * np.sqrt(2 * 9.80665 * gap)
            drag = reach * radius ** (2 / 3) * np.sqrt(gap / length) / 0.035
            return np.sign(outer - nextlevel) * (
                free if width == 20 else min(free, drag)
            )

        old = interp(now)
        if now != outer:
            lo, hi = sorted([now, outer])
            nxt = brentq(
                lambda x: interp(x) - old - 300 * rate(x), lo, hi, xtol=1.0e-10
            )
            rates.append(rate(nxt))
            now = nxt
        else:
            rates.append(0.0)
        levels.append(now)
    vol = interp(levels)
    rates = np.array(rates)
    error = abs(np.diff(vol) - rates[1:] * 300).sum() / max(1, 300 * abs(rates).sum())
    assert error < 1.0e-6 and min(vol) >= 0
    return dict(
        width=width,
        sill=sill,
        hmin=min(levels),
        hmax=max(levels),
        range_m3=np.ptp(vol),
        initial_m3=first,
        half_exchange_m3=150 * abs(rates).sum(),
        residual=error,
        peak=max(abs(rates)),
        delay_min=5 * (int(np.argmax(levels)) - int(np.argmax(h))),
    )


if __name__ == "__main__":
    z, s, ref = capacity()
    checks = []
    for c in CASES:
        with np.load(SCR / (c + "-dutch-stage.npz")) as p:
            assert p["names"].tolist()[-2] == "west"
            h = p["z"][:, -2]
            assert h.max() <= z.max()
        for w, crest in [(10, -0.42), (16, -0.42), (20, -0.42), (10, 1.5)]:
            checks.append(
                dict(
                    case=c,
                    capacity_exchange=0.5 * abs(np.diff(np.interp(h, z, ref))).sum(),
                    mobile_exchange=0.5 * abs(np.diff(np.interp(h, z, s))).sum(),
                    **solve(h, w, crest, (z, s)),
                )
            )
    csv_rows("capacity-check", checks)
