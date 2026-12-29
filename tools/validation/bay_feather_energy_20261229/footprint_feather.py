"""Visible surface, no assumed depth. Contains modified Copernicus Sentinel data 2022."""

import json

import numpy as np
from pyproj import Transformer
from scipy import ndimage

from feather_inputs import BIO, OBS, digest, read, save

# Fixed UTM 10N cutlines split the existing crop into nonoverlapping windows.
WINDOWS = {
    "low": (617100, 4367950, 620850, 4369900),
    "outlet": (615600, 4362350, 621100, 4367950),
    "downstream": (615600, 4358330, 621100, 4362350),
    "basin_crop": (615320, 4368200, 617100, 4371020),
}
TARGET = {"low": ["FRA"], "outlet": ["FTA", "FOW"], "downstream": ["FOW", "GRL"]}


def overview(p):
    meta = json.loads(p.read_bytes())
    source = p.with_suffix(".npz")
    assert digest(source) == meta["sha256"] and meta["crs"] == 32610
    a, _, x0, _, b, y0 = meta["affine"][:6]
    assert a == 10 and b == -10
    with np.load(source) as z:
        scl = z["scl"].repeat(2, 0).repeat(2, 1)
        g, v = z["green"].astype(float), z["nir"].astype(float)
    good = np.isin(scl, (4, 5, 6, 7)) & (g > 0) & (v > 0)
    x = x0 + (np.arange(g.shape[1]) + 0.5) * a
    y = y0 + (np.arange(g.shape[0]) + 0.5) * b
    sensors = read("identity", BIO)
    tr = Transformer.from_crs(4326, 32610, always_xy=True)
    points = {}
    for site in ("FRA", "FTA", "FOW", "GRL"):
        lat, lon = map(float, sensors[site]["coordinates"].split()[1::2])
        points[site] = tr.transform(lon, lat)
    windows = {}
    for key, (left, bottom, right, top) in WINDOWS.items():
        j = (y >= bottom) & (y < top)
        i = (x >= left) & (x < right)
        take = np.ix_(j, i)
        q = {
            "box_m": WINDOWS[key],
            "known": good[take].mean(),
            "crop_m2": 100 * good[take].size,
        }
        windows[key] = q
        for option, mask in (
            ("sign", good & (g > v)),
            ("strict", good & (g - v > 0.1 * (g + v))),
            ("relaxed", good & (g - v > -0.1 * (g + v))),
            ("class", scl == 6),
        ):
            water = mask[take]
            names, n = ndimage.label(water, structure=np.ones((3, 3), int))
            areas = np.bincount(names.ravel())[1:] * 100
            details = {
                "total": int(areas.sum()),
                "components": n,
                "largest": int(areas.max()) if n else 0,
            }
            for site in TARGET.get(key, []):
                easting, northing = points[site]
                dist = (x[i][None, :] - easting) ** 2 + (y[j][:, None] - northing) ** 2
                if n:
                    idx = np.argmin(np.where(water, dist, np.inf))
                    label = names.ravel()[idx]
                    details[site] = {
                        "offset_m": float(np.sqrt(dist.ravel()[idx])),
                        "area": areas[label - 1],
                        "label": label,
                    }
            q[option] = details
        print(
            source.stem[:19],
            key,
            [q[v]["largest"] for v in ("sign", "strict", "relaxed", "class")],
            q["sign"],
        )
    return {
        "crop": meta["affine"],
        "input": meta["sha256"],
        "station_xy": points,
        "zones": windows,
    }


if __name__ == "__main__":
    records = {p.stem: overview(p) for p in sorted(OBS.glob("S2*.receipt"))}
    assert len(records) == 2
    save("footprint", records)
