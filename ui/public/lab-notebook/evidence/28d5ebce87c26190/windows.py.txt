"""Read small public COG windows. Signed locations are never persisted."""

import json
import logging
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import rasterio
from address import digest
from fields import HERE, PARTIAL, read
from frame import MID, START, imagery
from rasterio.windows import Window

DATES = (PARTIAL[0], START, MID)
BANDS = ("green", "swir16")
PREFIX = "https://landsateuwest.blob.core.windows.net/landsat-c2/"
SIGN = "https://planetarycomputer.microsoft.com/api/sas/v1/sign"


def region(item):
    path = imagery.root / (item["id"] + ".tif")
    with rasterio.open(path) as qa:
        lon, lat, q = imagery.read_pixels(qa)
        from pyproj import Transformer

        transform = Transformer.from_crs(4326, qa.crs, always_xy=True)
        i, j = qa.index(*transform.transform(lon[0, 0], lat[0, 0]))
        window = Window(j, i, q.shape[1], q.shape[0])
        assert np.array_equal(qa.read(1, window=window), q)
        assert q.size < 500000
        return window, qa.transform, qa.crs


def record(day, band, cache):
    item = next(x for x in imagery.scenes if x["properties"]["datetime"][:10] == day)
    asset = item["assets"][band]
    href = asset["href"]
    spec = asset["raster:bands"][0]
    assert href.startswith(PREFIX) and "?" not in href
    assert spec["scale"] == 0.0000275 and spec["offset"] == -0.2 and spec["nodata"] == 0
    window, transform, crs = region(item)
    dest = cache / (day + "-" + band + ".npy")
    if not dest.exists():
        try:
            with urlopen(SIGN + "?" + urlencode({"href": href}), timeout=10) as result:
                signed = json.load(result)["href"]
            assert signed.split("?")[0] == href
            with (
                rasterio.Env(
                    GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                    GDAL_HTTP_CONNECTTIMEOUT=8,
                    GDAL_HTTP_TIMEOUT=15,
                    GDAL_HTTP_MAX_RETRY=0,
                ),
                rasterio.open("/vsicurl/" + signed) as src,
            ):
                assert src.crs == crs and src.transform == transform
                a = src.read(1, window=window)
                assert a.dtype == np.uint16 and a.shape == (window.height, window.width)
            with dest.open("xb") as stream:
                np.save(stream, a, allow_pickle=False)
        except (OSError, rasterio.errors.RasterioError, RuntimeError) as error:
            print("Unavailable", day, band, type(error).__name__, flush=True)
            return None
    return {
        "source": href,
        "bands": spec,
        "sha256": digest(dest),
        "window": dict(window.todict()),
        "crs": crs.to_string(),
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    logging.disable(logging.CRITICAL)
    cache = Path(sys.argv[2])
    assert cache.is_dir() and not cache.resolve().is_relative_to(HERE.parents[2])
    assert (
        digest(imagery.root / "catalog.json")
        == read(HERE.parent / "new_hope_events_20261230/imagery.json")["catalog_sha256"]
    )
    for day in DATES:
        for band in BANDS:
            r = record(day, band, cache)
            if r is None:
                raise SystemExit(1)
            print(day, band, r["sha256"], flush=True)
