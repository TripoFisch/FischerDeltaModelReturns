"""Small public USDA NAIP cutouts for the CDEC water-quality sites."""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import rasterio
from im_sources import IMAGE, SOURCES
from pyproj import Transformer
from scipy.ndimage import label

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "bay_feather_outlets_20261229"
CACHE = Path(os.environ["SCR"])
MOSAIC = IMAGE.format(2022)
COORDS = 32610
MAPPER = Transformer.from_crs(4326, COORDS, always_xy=True)
SITES = ("WQ4", "WQ5")
PLAN = ("pool", *SITES)


def save(tag, v):
    (HERE / (tag + ".json")).write_text(
        json.dumps(v, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def read(tag, base=HERE):
    return json.loads((base / (tag + ".json")).read_bytes())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def location(code):
    t = read("identity", PREVIOUS)["stations"][code]["position"]
    a, b = map(float, (s.rstrip("°") for s in t[1::2]))
    assert 39.4 < a < 39.6 and -121.7 < b < -121.4
    return MAPPER.transform(b, a)


def registry():
    query = {}
    grids = {}
    for code in PLAN:
        overview = code == "pool"
        side = 4800 if overview else 600
        n = 1024 if overview else 600
        x, y = map(
            round,
            np.mean([location(k) for k in SITES], axis=0)
            if overview
            else location(code),
        )
        bounds = [x - side // 2, y - side // 2, x + side // 2, y + side // 2]
        grids[code] = {"bounds": bounds, "epsg": COORDS, "n": n}
        box = ",".join(map(str, bounds))
        query["tile-" + code] = (
            MOSAIC
            + "/exportImage?"
            + urlencode(
                {
                    "bbox": box,
                    "bboxSR": COORDS,
                    "size": f"{n},{n}",
                    "imageSR": COORDS,
                    "format": "tiff",
                    "pixelType": "U8",
                    "interpolation": "RSP_NearestNeighbor",
                    "bandIds": "0,1,2,3",
                    "compression": "LZ77",
                    "adjustAspectRatio": "false",
                    "f": "image",
                }
            )
        )
        query["dates-" + code] = (
            MOSAIC
            + "/query?"
            + urlencode(
                {
                    "where": "Category=1",
                    "geometryType": "esriGeometryEnvelope",
                    "geometry": box,
                    "inSR": COORDS,
                    "spatialRel": "esriSpatialRelIntersects",
                    "outFields": "Name",
                    "returnGeometry": "false",
                    "f": "json",
                }
            )
        )
    return {
        "credit": "USDA NAIP via California Department of Fish and Wildlife, CC BY",
        "license": SOURCES[2022],
        "grids": grids,
        "queries": query,
    }


def retrieve():
    import requests

    item = read("registry")
    assert item == registry()
    for k, url in item["queries"].items():
        assert url.startswith(MOSAIC) and len(item["queries"]) == 6
        p = CACHE / (k + ".bin")
        receipt = p.with_suffix(".receipt")
        if receipt.exists():
            continue
        assert not p.exists()
        limit = 8000000 if k.startswith("tile-") else 300000
        time.sleep(1.0)
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon/2.1.3 Feather sensor study"},
            stream=True,
            allow_redirects=False,
            timeout=(10, 60),
        ) as reply:
            assert reply.status_code == 200
            raw = reply.raw.read(limit + 1, decode_content=True)
            assert len(raw) <= limit
            assert (
                raw[:2] in (b"II", b"MM")
                if k.startswith("tile-")
                else "features" in json.loads(raw)
            )
            rec = {
                "url": url,
                "status": reply.status_code,
                "modified": reply.headers.get("Last-Modified"),
                "retrieved": datetime.now(UTC).isoformat(),
                "sha256": sha256(raw).hexdigest(),
                "bytes": len(raw),
            }
        p.write_bytes(raw)
        receipt.write_text(json.dumps(rec, indent=1) + "\n")
        print(k, len(raw), flush=True)


def receipts():
    result = {}
    for k, url in registry()["queries"].items():
        p = CACHE / (k + ".bin")
        row = json.loads(p.with_suffix(".receipt").read_bytes())
        assert (
            row["sha256"] == digest(p)
            and row["url"] == url
            and row["bytes"] == p.stat().st_size
        )
        result[k] = row
    return result


def load(k):
    g = registry()["grids"][k]
    with rasterio.open(CACHE / ("tile-" + k + ".bin")) as r:
        assert r.width == r.height == g["n"] and r.dtypes == ("uint8",) * 4
        assert r.crs.to_epsg() == COORDS
        np.testing.assert_allclose(list(r.bounds), g["bounds"], atol=0.0001, rtol=0)
        return r.read(), r.transform


def inspect():
    record = {"receipts": receipts(), "flights": {}, "coordinates": {}}
    for k in PLAN:
        a, t = load(k)
        p = json.loads((CACHE / ("dates-" + k + ".bin")).read_bytes())
        assert not p.get("exceededTransferLimit")
        names = sorted({v["attributes"]["Name"] for v in p["features"]})
        assert names and all(n.split("_")[-2].startswith("2022") for n in names)
        record["flights"][k] = names
        if k == "pool":
            continue
        green, nir = a[[1, 3]].astype(float)
        u, v = ~t * location(k)
        dist = {}
        for lim in (-0.1, 0, 0.1):
            water = (green - nir) > lim * (green + nir)
            m, _ = label(water)
            sizes = np.bincount(m.ravel())
            ok = (m > 0) & (sizes[m] * t.a**2 >= 100.0)
            y, x = np.where(ok)
            pixels = np.hypot(x + 0.5 - u, y + 0.5 - v)
            dist[str(lim)] = pixels.min() * t.a if pixels.size else None
        record["coordinates"][k] = {"center": location(k), "distance_to_water_m": dist}
    record["separation_m"] = np.linalg.norm(np.subtract(*[location(s) for s in SITES]))
    return record


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "register":
        save("registry", registry())
    elif mode == "get":
        retrieve()
    elif mode == "inspect":
        save("imagery", inspect())
    else:
        raise ValueError(mode)
