"""Offset-insensitive water contrast, retaining the incorrect first interpretation."""

import numpy as np
from rasterio.transform import Affine
from rasterio.warp import transform

from bank_spawn import SITES, capture, retrieve
from spawn_inputs import read, save


def fraction(mask, valid):
    return {
        "n": int(valid.sum()),
        "count": int(mask[valid].sum()),
        "share": float(mask[valid].mean()) if valid.any() else None,
    }


def estimate(scene, source, raw):
    assert source["scene"] == scene["id"]
    green, nir = (source["bands"][k]["band"] for k in ("green", "nir"))
    assert green["scale"] == nir["scale"] == 0.0001
    assert green["offset"] == nir["offset"] == -0.1
    h = source["affine"]
    mapping = Affine(*h[:6])
    props = scene["properties"]
    c = raw["scl"].repeat(2, 0).repeat(2, 1)
    water = c == 6
    g = raw["green"].astype(float)
    n = raw["nir"].astype(float)
    known = np.isin(c, [4, 5, 6, 7]) & (g > 0) & (n > 0)
    ok = water & known
    d = g - n
    equal = np.sign(d) == np.sign((g - 1000) - (n - 1000))
    assert equal[known].all()
    report = {
        "applied": props["earthsearch:boa_offset_applied"],
        "processing": props["s2:processing_baseline"],
        "surface_water_medians": [float(np.median(a[ok])) for a in (g, n)],
        "nonnegative_after_offset": fraction((g >= 1000) & (n >= 1000), ok),
        "nonnegative_unshifted": fraction((g >= 0) & (n >= 0), ok),
        "contrast_water": fraction(d > 0, ok),
        "contrast_land": fraction(d > 0, known & np.isin(c, [4, 5])),
    }
    # Sign does not require interpreting the denominator at all. The other
    # two thresholds use a DN ratio strictly for sensitivity.
    masks = {
        "sign": known & (d > 0),
        "strict": known & (d > 0.10 * (g + n)),
        "relaxed": known & (d > -0.10 * (g + n)),
        "water": water,
    }
    station = read("identity")
    points = report["points"] = {}
    for site in SITES:
        lat, lon = [float(v) for v in station[site]["coordinates"].split()[1::2]]
        x, y = transform("EPSG:4326", 32610, [lon], [lat])
        dx = mapping.c + mapping.a * (np.arange(g.shape[1]) + 0.5) - x[0]
        dy = mapping.f + mapping.e * (np.arange(g.shape[0]) + 0.5) - y[0]
        i, j = int(abs(dy).argmin()), int(abs(dx).argmin())
        radius = np.hypot(dy[:, None], dx[None])
        q = points[site] = {"green": g[i, j], "nir": n[i, j], "scl": int(c[i, j])}
        for k, mask in masks.items():
            q[k] = {
                "closest_center_m": radius[mask].min(),
                "site": bool(mask[i, j]),
                "within_50": fraction(mask, radius <= 50.0),
            }
        print(site, {k: round(q[k]["closest_center_m"], 1) for k in masks})
    return report


if __name__ == "__main__":
    out = {}
    for scene in retrieve():
        file, meta = capture(scene)
        out[scene["id"]] = estimate(scene, meta, np.load(file, allow_pickle=False))
        print(out[scene["id"]]["nonnegative_after_offset"])
    save("offset", out)
