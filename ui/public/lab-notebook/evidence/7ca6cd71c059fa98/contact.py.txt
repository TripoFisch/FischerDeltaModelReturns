"""Which parts of a connected opening are required for a finite strip?"""

import json
import sys
from pathlib import Path

import numpy as np
from belt import cross
from checksources import DR, load, save
from fetch import digest
from scipy.ndimage import label, maximum_filter1d
from sill import BLOCK, FLAT


def contact(tile, span, level):
    centers = maximum_filter1d(tile, span, axis=1, mode="constant", cval=BLOCK)
    open_now = centers <= level
    assert cross(open_now, False) and not cross(centers < level, False)
    region, _ = label(open_now)
    keys = np.intersect1d(region[0], region[-1])
    new = (centers == level) & np.isin(region, keys[keys > 0])
    assert new.any()
    assert not cross(open_now & ~new, False)
    rr, cc = np.where(new)

    def required(mask):
        return not cross(open_now & ~mask, False)

    rows = np.unique(rr)
    # If many cells share a contour, test grouped rows rather than
    # allowing quadratic growth with the DEM extent.
    step = max(1, int(np.ceil(len(rows) / 24)))
    indispensable = []
    for k in range(0, len(rows), step):
        sub = rows[k : k + step]
        trial = np.zeros_like(new)
        trial[sub] = new[sub]
        if required(trial):
            indispensable.append(
                [int(min(sub) - len(tile) // 2), int(max(sub) - len(tile) // 2)]
            )
    components, n = label(new)
    extents = []
    if n <= 24:
        for i in range(1, n + 1):
            mask = components == i
            if required(mask):
                yr, xr = np.where(mask)
                extents.append(
                    {
                        "dx": [
                            int(t - tile.shape[1] - 90) for t in (xr.min(), xr.max())
                        ],
                        "dy": [int(t - len(tile) // 2) for t in (yr.min(), yr.max())],
                    }
                )
        necessary = len(extents)
    else:
        necessary = None
    masked = maximum_filter1d(
        np.where(tile == FLAT, BLOCK, tile), span, axis=1, mode="constant", cval=BLOCK
    )
    depends = not cross(masked <= level, False)
    dx = cc - tile.shape[1] - 90
    dy = rr - len(tile) // 2
    return {
        "needs_flattened": depends,
        "contact_centers": len(rr),
        "clusters": n,
        "required_clusters": necessary,
        "required_extents": extents,
        "dx": [int(dx.min()), int(dx.max())],
        "dy": [int(dy.min()), int(dy.max())],
        "clearance_m": int(min(cc.min(), tile.shape[1] - 1 - cc.max())),
        "row_group_size": step,
        "required_rows": indispensable,
        "level_cm": level,
    }


def run(source, target, boundary, out):
    assert digest(target / "bare.npz") == load(DR, "survey.json")["sha256"]["bare.npz"]
    x, y = map(
        round, json.loads((out / "thresholds.json").read_bytes())["station_pixel"]
    )
    ridges = json.loads((out / "ridge.json").read_bytes())
    with np.load(target / "bare.npz") as a:
        z = np.rint(a["z"] * 100).astype(np.int16)
    results = {}
    for key, cases in ridges.items():
        h, w = map(int, key.split("_"))
        tile = z[y - h // 2 : y + h // 2, x - w : x - 90]
        results[key] = {}
        for span, r in cases.items():
            item = contact(tile, int(span), r["pass_cm"])
            results[key][span] = item
            print(key, span, item)
    save(out / "contacts.json", results)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
