"""Exclusive surface assignment on the connected Delta elevation grid."""

import json
import sys
from pathlib import Path

import numpy as np
from terrain import assign, connected, prepare

CODES = (172, 173, 174, 25, 26, 27, 30)


def inventory(inputs, x):
    xx, yy, traces, stations, masks, _meta, z = prepare(inputs, x / "turner")
    keys, distance, _ = assign(xx, yy, traces)
    mapped, _ = connected(masks["mapped"], xx, yy, stations["USGS"])
    water, _ = connected(masks["dem_zero"], xx, yy, stations["USGS"])
    # Anchor all stages at the exact same wet cell to prevent spurious jumps.
    point = stations["USGS"]
    costs = (xx[None, :] - point.x) ** 2 + (yy[:, None] - point.y) ** 2
    source = np.zeros_like(water)
    source.flat[np.argmin(np.where(water, costs, np.inf))] = True
    rows = []
    last = water
    for level in np.arange(0, 401, 5):
        active, _ = connected(
            (np.abs(z) < 200) & (z < level / 100), xx, yy, point, source
        )
        if not rows:
            np.testing.assert_array_equal(active, water)
        else:
            assert not np.any(last & ~active)
        last = active
        rows.append((int(level), totals(active, keys, distance)))
    return {
        "mapped": totals(mapped, keys, distance),
        "areas": {level: record for level, record in rows},
    }


def totals(mask, keys, distance):
    return {
        str(radius): [
            int(v * 100)
            for v in np.bincount(keys[mask & (distance <= radius)], minlength=175)[
                list(CODES)
            ]
        ]
        for radius in (300, 600)
    }


def curve(storage, s, code_ix, radius):
    z = np.asarray([int(v) / 100 for v in storage["areas"]])
    a = np.asarray([row[radius][code_ix] for row in storage["areas"].values()], float)
    assert min(s) >= z[0] and max(s) <= z[-1] and np.all(np.diff(a) >= 0)
    # Piecewise linear connected surface, trapezoidal primitive.
    vol = np.r_[0, np.cumsum(0.5 * (a[1:] + a[:-1]) * np.diff(z))]
    j = np.minimum(len(z) - 2, np.searchsorted(z, s, side="right") - 1)
    surface = np.interp(s, z, a)
    return surface, vol[j] + (s - z[j]) * (a[j] + surface) * 0.5


if __name__ == "__main__":
    out = inventory(Path(sys.argv[1]), Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n")
    for level in (0, 100, 150, 200, 250):
        print(level, out["areas"][level])
    print(out["mapped"])
