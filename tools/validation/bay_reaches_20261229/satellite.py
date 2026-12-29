"""Pinned Earth Search scenes, 10 m surface reflectance and scene quality pixels."""

from pathlib import Path
import os, hashlib, json, sys
import requests
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
import numpy as np

D = Path(__file__).resolve().parent
ROOT = Path(os.environ["SCR"])
AREA = (-121.865, 38.009, -121.74, 38.08)
CAT = "https://earth-search.aws.element84.com/v1/search"
SCENES = ("S2A_10SFH_20250818_0_L2A", "S2B_10SFH_20250801_0_L2A")
BANDS = ("green", "nir", "red", "blue", "scl")


def source():
    r = requests.get(
        CAT,
        params=dict(
            collections="sentinel-2-l2a",
            bbox=",".join(map(str, AREA)),
            datetime="2025-07-01T00:00:00Z/2025-09-15T23:59:59Z",
            limit=90,
        ),
        timeout=45,
    )
    r.raise_for_status()
    s = r.json()
    assert len(s["features"]) == s["numberMatched"]
    return s


def pull(s):
    receipt = dict(
        search=CAT, box=AREA, original_scenes=len(s["features"]), selected={}
    )
    for name in SCENES:
        f = next(row for row in s["features"] if row["id"] == name)
        q = receipt["selected"][name] = dict(
            time=f["properties"]["datetime"],
            cover=f["properties"]["eo:cloud_cover"],
            fields={},
        )
        parts = {}
        for var in BANDS:
            asset = f["assets"][var]
            link = asset["href"]
            assert link.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/")
            with rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_MAX_RETRY="2",
                GDAL_HTTP_TIMEOUT="44",
                GDAL_HTTP_RETRY_DELAY="1",
                CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
            ):
                with rasterio.open(link) as ds:
                    assert ds.crs.to_epsg() == 32610
                    bounds = transform_bounds("EPSG:4326", ds.crs, *AREA)
                    if var == "green":
                        w = from_bounds(*bounds, ds.transform)
                        # Align to 20 m for the scene classification layer.
                        start = np.floor(np.array((w.col_off, w.row_off)) / 2) * 2
                        size = np.ceil((np.array((w.width, w.height)) + 2) / 2) * 2
                        window = rasterio.windows.Window(*start, *size)
                        t = ds.window_transform(window)
                        box = rasterio.windows.bounds(window, ds.transform)
                        q["transform"] = list(t)
                    raw = ds.read(
                        1,
                        window=from_bounds(*box, ds.transform),
                        boundless=True,
                        fill_value=0,
                    )
                    assert raw.shape == tuple(
                        (size[::-1] // (2 if var == "scl" else 1)).astype(int)
                    )
                    info = asset.get("raster:bands", [{}])[0]
                    parts[var] = raw
                    q["fields"][var] = dict(
                        url=link,
                        metadata=info,
                        sha256=hashlib.sha256(raw.tobytes()).hexdigest(),
                        shape=raw.shape,
                    )
                    print(name, var, raw.shape, flush=True)
        np.savez_compressed(ROOT / (name + ".npz"), **parts)
    (ROOT / "scenes.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    pull(source() if len(sys.argv) == 1 else json.load(open(sys.argv[1])))
