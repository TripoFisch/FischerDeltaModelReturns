"""Extract small diagnostic windows over the historic failure. Never fetch a full raster."""

import json
from pathlib import Path
import re
import zipfile
import io

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.windows import from_bounds
import shapefile
from urllib.request import Request, urlopen
from metadata import files, ROOT
from coastal import BRANCH

HERE = Path(__file__).resolve().parent
SOUTH = 4228450
WEST = 631300
NORTH = 4235800
EAST = 638800
POS = json.loads((HERE.parent / "new_hope_events_20261230/path.json").read_bytes())[
    "site"
]


def noaa():
    with zipfile.ZipFile(ROOT / "index.zip") as z:
        assert sum(p.file_size for p in z.infolist()) < 1_000_000
        files = {
            p.rsplit(".", 1)[1]: io.BytesIO(z.read(p))
            for p in z.namelist()
            if p.endswith((".shp", ".shx", ".dbf"))
        }
    with shapefile.Reader(**files) as r:
        for feature in r.iterShapeRecords():
            a, b, c, d = feature.shape.bbox
            if a <= POS[0] <= c and b <= POS[1] <= d:
                name = feature.record.location
                assert re.fullmatch(r"10[A-Z]{3}[0-9]{6}\.tif", name)
                assert int(feature.record.missionid) == 9368
                yield BRANCH + name


def open_source(url):
    assert url.startswith(
        (
            BRANCH,
            "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/",
        )
    )
    assert url.endswith(".tif") and "?" not in url
    with urlopen(Request(url, headers={"Range": "bytes=0-255"}), timeout=12) as f:
        assert f.status == 206
    return rasterio.open("/vsicurl/" + url)


def setup():
    return rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        GDAL_HTTP_CONNECTTIMEOUT=8,
        GDAL_HTTP_TIMEOUT=26,
        GDAL_HTTP_MAX_RETRY=1,
        GDAL_HTTP_RETRY_DELAY=0.5,
        GDAL_CACHEMAX=160_000_000,
    )


def grab():
    urls = [next(noaa())] + [
        i["downloadURL"] for k, i in files().items() if "y424" in k
    ]
    for i, url in enumerate(urls):
        if (ROOT / f"profile{i}.npz").is_file():
            continue
        try:
            with setup(), open_source(url) as src:
                print(
                    url,
                    src.shape,
                    src.res,
                    src.block_shapes,
                    src.crs,
                    src.units,
                    src.nodata,
                    flush=True,
                )
                assert (
                    src.res == [(0.5, 0.5), (1, 1), (1, 1)][i]
                    and src.block_shapes[0][1] <= 3072
                )
                crs = 3717 if i == 0 else 26910
                tr = Transformer.from_crs(4326, crs, always_xy=True)
                x, y = tr.transform(*POS)
                win = (
                    from_bounds(x - 1300, y - 160, x + 160, y + 160, src.transform)
                    .round_offsets()
                    .round_lengths()
                )
                arr = src.read(1, window=win, masked=True, boundless=True).filled(
                    np.nan
                )
                print(
                    x,
                    y,
                    win,
                    arr.size,
                    np.isfinite(arr).sum(),
                    np.nanpercentile(arr, [5, 50, 95]),
                    flush=True,
                )
                with (ROOT / f"profile{i}.npz").open("xb") as f:
                    np.savez_compressed(
                        f,
                        z=arr,
                        transform=np.asarray(src.window_transform(win)[:6]),
                        crs=crs,
                        url=url,
                    )
        except (
            ValueError,
            KeyError,
            OSError,
            AssertionError,
            rasterio.errors.RasterioError,
        ) as e:
            print(url, type(e).__name__, getattr(e, "code", None), flush=True)


if __name__ == "__main__":
    grab()
