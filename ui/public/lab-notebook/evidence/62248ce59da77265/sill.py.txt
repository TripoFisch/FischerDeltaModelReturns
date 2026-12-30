"""Minimum traversable level on terrain strips. No datum conversion."""

import sys
from pathlib import Path

import numpy as np
from belt import cross
from checksources import DR, LIFT, D, load, priors, save
from fetch import digest
from pyproj import Transformer
from rasterio.transform import Affine
from scipy.ndimage import maximum_filter1d

BLOCK = 32767
FLAT = 389


def threshold(z, w, diagonal):
    # Reduce each row to all centers having an open transverse span of w.
    # Padding forbids extending beyond an edge of the available terrain.
    field = (
        z
        if w == 1
        else maximum_filter1d(z, size=w, axis=1, mode="constant", cval=BLOCK)
    )
    lo = int(field.min(axis=1).max()) - 1
    assert not cross(field <= lo, diagonal)
    if lo + 1 == BLOCK:
        return None
    if cross(field <= lo + 1, diagonal):
        return lo + 1
    hi = BLOCK - 1
    if not cross(field <= hi, diagonal):
        return None
    while hi > lo + 1:
        m = (hi + lo) // 2
        if cross(field <= m, diagonal):
            hi = m
        else:
            lo = m
    assert cross(field <= hi, diagonal) and not cross(field < hi, diagonal)
    return hi


def synthetic():
    field = np.zeros((10, 40), dtype=np.int16)
    field[5, :] = 10
    field[5, 5:15] = 3
    assert threshold(field, 1, False) == 3
    assert threshold(field, 10, False) == 3
    assert threshold(field, 11, False) == 10
    assert threshold(field, 41, True) is None
    diag = 10 * (1 - np.eye(10, dtype=np.int16))
    assert threshold(diag, 1, False) == 10 and threshold(diag, 1, True) == 0


def run(source, target, boundary, out):
    synthetic()
    point = load(LIFT, "sources.json")["1998"]["station"]
    geometry = load(DR, "survey.json")
    assert digest(target / "bare.npz") == geometry["sha256"]["bare.npz"]
    with np.load(target / "bare.npz") as a:
        assert int(a["epsg"]) == 26910 and a["z"].shape == (2060, 3030)
        affine = Affine(*a["affine"][:6])
        assert (affine.a, affine.e) == (1.0, -1.0)
        z = np.rint(a["z"] * 100).astype(np.int16)
        assert int(z.min()) == FLAT
    f = Transformer.from_crs(4326, 26910, always_xy=True)
    x, y = ~affine * f.transform(*point)
    prior = priors()
    table = load(D.parent / "delta_flood_onset_20261230", "inputs.json")["records"]
    single = max(
        (r for r in table.values() if r["components"] == 1), key=lambda v: v["flow"]
    )
    assert abs(single["flow"] - prior["single"]) < 1.0e-8
    inc = prior["activation_level"] - single["level"]
    modes = {
        "default": (300, 1400, 90, 0, False),
        "long": (600, 1400, 90, 0, False),
        "longest": (1200, 1400, 90, 0, False),
        "far": (300, 1400, 300, 0, False),
        "narrow": (300, 1000, 90, 0, False),
        "diagonal": (300, 1400, 90, 0, True),
        "west_shift": (300, 1400, 90, -50, False),
        "east_shift": (300, 1400, 90, 50, False),
    }
    results = {}
    for label, (length, extent, exclusion, dx, diagonal) in modes.items():
        cx = round(x) + dx
        selected = z[round(y) - length // 2 : round(y) + length // 2]
        results[label] = {}
        for side, sl in [
            ("west", slice(cx - extent, cx - exclusion)),
            ("east", slice(cx + exclusion, cx + extent)),
        ]:
            tile = selected[:, sl]
            assert tile.shape == (length, extent - exclusion)
            floor = int(tile.min())
            records = {}
            for blocked in (False, True):
                data = np.where(tile == FLAT, BLOCK, tile) if blocked else tile
                values = [threshold(data, w, diagonal) for w in (1, 30, 60)]
                assert np.min(np.diff([BLOCK if h is None else h for h in values])) >= 0
                records["flat_removed" if blocked else "terrain"] = values
            result = {
                "floor_cm": floor,
                "flat_fraction": float(np.mean(tile == FLAT)),
                "based_cm": [
                    h - floor if h is not None else None for h in records["terrain"]
                ],
                **records,
            }
            results[label][side] = result
        print(
            label,
            [
                (k, d["floor_cm"], d["terrain"], d["flat_removed"])
                for k, d in results[label].items()
            ],
            flush=True,
        )
    save(
        out / "thresholds.json",
        {
            "apertures": [1, 30, 60],
            "station_pixel": [x, y],
            "stage_change_m": inc,
            "cases": results,
            "modes": modes,
            "source": geometry["sha256"]["bare.npz"],
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
