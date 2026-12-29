"""Fetch only public elevation subsets and acquisition metadata for the Dutch parcels."""

import json, hashlib, os
from pathlib import Path
import numpy as np
import requests, rasterio
from rasterio.windows import Window, from_bounds
from rasterio.warp import transform_bounds
from sherman import HERE, SCR, save

CAT = json.loads((HERE / "dutch-elevation-catalog.json").read_text())["Digital"][
    "products"
]


def fetch(name, key):
    site = CAT[key]
    link = site["downloadURL"]
    assert link.startswith(
        "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_"
    )
    root = link.rsplit("/", 1)[0]
    data = dict(href=link, docs=[])
    for loc in [link + ".xml", link[:-4] + ".xml", site["metaUrl"] + "?format=json"]:
        try:
            resp = requests.get(loc, timeout=25)
            print(resp.status_code, loc)
            if resp.status_code == 200 and len(resp.content) < 3000000:
                n = name + "-source-" + str(len(data["docs"]))
                data["docs"].append(
                    dict(
                        source=loc,
                        file=n,
                        sha256=hashlib.sha256(resp.content).hexdigest(),
                    )
                )
                (SCR / n).write_bytes(resp.content)
        except requests.RequestException:
            pass
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        GDAL_HTTP_TIMEOUT="50",
        GDAL_HTTP_MAX_RETRY="1",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
    ):
        with rasterio.open(link) as f:
            print(f.crs, f.shape, f.block_shapes, f.bounds, flush=True)
            bounds = transform_bounds(
                "EPSG:4326", f.crs, -121.699, 37.994, -121.663, 38.016
            )
            win = from_bounds(*bounds, f.transform).round_offsets().round_lengths()
            assert win.width * win.height < 11_000_000
            z = f.read(1, window=win, masked=True).astype("float32").filled(np.nan)
            data["no_coverage"] = not np.isfinite(z).any()
            t = f.window_transform(win)
            data.update(
                transform=list(t),
                shape=z.shape,
                crs=str(f.crs),
                sha256=hashlib.sha256(z.tobytes()).hexdigest(),
                raster_blocks=f.block_shapes,
                metadata=f.tags(),
                n=int(np.isfinite(z).sum()),
            )
    np.savez_compressed(SCR / (name + ".npz"), bed=z)
    save(name + "-elevation.json", data)
    print(
        z.shape,
        np.isfinite(z).mean(),
        np.nanpercentile(z, [5, 50, 95]) if np.isfinite(z).any() else None,
    )


if __name__ == "__main__":
    import sys

    fetch(*(("contracosta", 0) if sys.argv[1] == "new" else ("sacramento", 1)))
