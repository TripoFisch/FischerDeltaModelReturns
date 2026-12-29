"""Position and shoreline check only. Contains modified Copernicus Sentinel data 2022."""

import json

import numpy as np
import rasterio
import requests
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
from shapely.geometry import box, shape

from spawn_inputs import CACHE, digest, save

AREA = (-121.659, 39.357, -121.582, 39.480)
CAT = "https://earth-search.aws.element84.com/v1/search"
AERIAL = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.651,39.438,-121.595,39.473&bboxSR=4326&imageSR=3857&size=1050,850&format=jpg&f=image"
SITES = ("FRA", "THA", "FTA", "FOW", "GRL")
BANDS = ("green", "nir", "scl")


def retrieve():
    snap = CACHE / "outlet.jpg"
    if not snap.exists():
        r = requests.get(AERIAL, timeout=45)
        r.raise_for_status()
        assert r.content.startswith(b"\xff\xd8") and len(r.content) < 2500000
        snap.write_bytes(r.content)
    query = {
        "collections": "sentinel-2-l2a",
        "bbox": ",".join(map(str, AREA)),
        "datetime": "2022-05-12T00:00:00Z/2022-07-31T23:59:59Z",
        "limit": 90,
    }
    p = CACHE / "earth.json"
    if not p.exists():
        r = requests.get(CAT, params=query, timeout=45)
        r.raise_for_status()
        assert len(r.content) < 5500000 and r.json()["features"]
        p.write_bytes(r.content)
    rows = json.loads(p.read_bytes())
    assert len(rows["features"]) == rows["numberMatched"]

    def key(d):
        return (d["properties"]["eo:cloud_cover"], d["properties"]["datetime"], d["id"])

    usable = [f for f in rows["features"] if shape(f["geometry"]).covers(box(*AREA))]
    groups = [
        [f for f in usable if (key(f)[1][:10] < "2022-06-21") == flag]
        for flag in (True, False)
    ]
    chosen = [min(g, key=key) for g in groups if g]
    assert len(chosen) == 2
    details = {
        "aerial": {"url": AERIAL, "sha256": digest(snap)},
        "request": requests.Request("GET", CAT, params=query).prepare().url,
        "search_sha256": digest(p),
        "found": len(rows["features"]),
        "eligible": len(usable),
        "selected": [key(v) for v in chosen],
        "box": AREA,
    }
    save("scenes", details)
    print(details["selected"], flush=True)
    return chosen


def capture(d):
    raw = {}
    meta = {}
    code = d["id"]
    output = CACHE / (code + ".npz")
    receipt = output.with_suffix(".receipt")
    if output.is_file():
        rec = json.loads(receipt.read_bytes())
        assert rec["sha256"] == digest(output)
        return output, rec
    for name in BANDS:
        asset = d["assets"][name]
        url = asset["href"]
        assert url.startswith(
            "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
        ) and url.endswith(".tif")
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_MAX_RETRY="2",
                GDAL_HTTP_TIMEOUT="40",
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
            ),
            rasterio.open(url) as g,
        ):
            assert g.crs.to_epsg() == 32610
            if name == "green":
                bounds = transform_bounds("EPSG:4326", g.crs, *AREA)
                win = from_bounds(*bounds, g.transform)
                p = 2 * np.floor(np.array([win.col_off, win.row_off]) / 2)
                size = 2 * np.ceil((np.array([win.width, win.height]) + 2) / 2)
                assert size.max() < 1550
                w = rasterio.windows.Window(*p, *size)
                affine = g.window_transform(w)
                bbox = rasterio.windows.bounds(w, g.transform)
            window = from_bounds(*bbox, g.transform)
            arr = g.read(1, window=window)
            assert arr.shape == tuple(size[::-1] // (2 if name == "scl" else 1))
            meta[name] = {
                "url": url,
                "shape": arr.shape,
                "band": asset.get("raster:bands", [{}])[0],
            }
            print(name, meta[name]["band"], flush=True)
            raw[name] = arr
    np.savez_compressed(output, **raw)
    rec = {
        "scene": code,
        "affine": list(affine),
        "crs": 32610,
        "bands": meta,
        "sha256": digest(output),
    }
    receipt.write_text(json.dumps(rec, indent=1) + "\n")
    return output, rec


def scene_metrics(path, meta):
    from rasterio.transform import Affine
    from rasterio.warp import transform

    from spawn_inputs import read

    data = np.load(path, allow_pickle=False)
    affine = Affine(*meta["affine"][:6])
    assert affine.a == 10 and affine.e == -10 and affine.b == affine.d == 0

    def reflectance(layer):
        raw = data[layer]
        q = meta["bands"][layer]["band"]
        return np.where(raw == q["nodata"], np.nan, raw * q["scale"] + q["offset"])

    g = reflectance("green")
    n = reflectance("nir")
    classes = data["scl"].repeat(2, 0).repeat(2, 1)
    stable = np.isin(classes, [4, 5, 6, 7]) & (g + n > 0.02)
    ndwi = np.divide(g - n, g + n, out=np.full_like(n, np.nan), where=stable)
    methods = {
        "index0": ndwi > 0,
        "index_high": ndwi > 0.1,
        "index_low": ndwi > -0.1,
        "scene_water": classes == 6,
    }
    coords = read("identity")
    details = {}
    for site in SITES:
        lat, lon = [float(v) for v in coords[site]["coordinates"].split()[1::2]]
        a, b = transform("EPSG:4326", "EPSG:32610", [lon], [lat])
        dx = affine.c + affine.a * (np.arange(g.shape[1]) + 0.5) - a[0]
        dy = affine.f + affine.e * (np.arange(g.shape[0]) + 0.5) - b[0]
        i, j = int(abs(dy).argmin()), int(abs(dx).argmin())
        r = np.hypot(dy[:, None], dx[None])
        cells = r <= 50.0
        report = details[site] = {
            "x": a[0],
            "y": b[0],
            "scl": int(classes[i, j]),
            "index": float(ndwi[i, j]) if stable[i, j] else None,
            "within50": int(cells.sum()),
            "usable": int(stable[cells].sum()),
        }
        for k, mask in methods.items():
            assert mask.any()
            report[k] = {
                "distance_m": r[mask].min(),
                "center": bool(mask[i, j]),
                "cells": int(mask[cells].sum()),
            }
        print(
            site,
            report["scl"],
            report["index"],
            report["usable"],
            {k: round(float(report[k]["distance_m"]), 1) for k in methods},
        )
    return details


if __name__ == "__main__":
    from spawn_inputs import save

    out = {}
    for d in retrieve():
        path, meta = capture(d)
        out[d["id"]] = {"metadata": meta, "sites": scene_metrics(path, meta)}
    save("water-check", out)
