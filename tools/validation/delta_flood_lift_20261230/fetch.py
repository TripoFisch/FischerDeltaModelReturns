"""Fetch only public observations in the registered window."""

import hashlib
import json
import logging
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.windows import Window

PREFIX = "https://landsateuwest.blob.core.windows.net/landsat-c2/"
SIGN = "https://planetarycomputer.microsoft.com/api/sas/v1/sign"
GAUGE = (-121.644339, 38.677487)
URLS = {
    "gauge.json": "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?"
    + urlencode(
        {
            "monitoring_location_id": "USGS-11453000",
            "datetime": "2011-01-01/2011-05-31",
            "parameter_code": "00060",
            "limit": 500,
            "f": "json",
        }
    ),
    "catalog.json": "https://planetarycomputer.microsoft.com/api/stac/v1/search?"
    + urlencode(
        {
            "collections": "landsat-c2-l2",
            "intersects": json.dumps({"type": "Point", "coordinates": GAUGE}),
            "datetime": "2011-01-01T00:00:00Z/2011-05-31T23:59:59Z",
            "limit": 100,
        }
    ),
    "elevation.tif": "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?"
    + urlencode(
        {
            "bbox": "-121.69,38.64,-121.60,38.71",
            "bboxSR": 4326,
            "imageSR": 4326,
            "size": "900,700",
            "format": "tiff",
            "pixelType": "F32",
            "noData": -9999.0,
            "interpolation": "RSP_BilinearInterpolation",
            "f": "image",
        }
    ),
}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scenes(cache):
    row = json.loads((cache / "catalog.json").read_bytes())
    assert not any(x.get("rel") == "next" for x in row["links"])
    return sorted(
        (v for v in row["features"] if v["id"].startswith("LT05")),
        key=lambda v: v["id"],
    )


def fetch(p, url):
    if not p.exists():
        with urlopen(url, timeout=24) as r:
            b = r.read(15000000)
        assert len(b) < 15000000
        if p.suffix == ".json":
            assert "features" in json.loads(b)
        else:
            assert b[:2] in [b"II", b"MM"], b[:60]
        with p.open("xb") as f:
            f.write(b)
    print(p.name, digest(p), flush=True)


def image(v, cache, band="qa_pixel"):
    suffix = "" if band == "qa_pixel" else "-" + band
    p = cache / (v["id"] + suffix + ".npz")
    if not p.exists():
        url = v["assets"][band]["href"]
        assert url.startswith(PREFIX) and "?" not in url
        with urlopen(SIGN + "?" + urlencode({"href": url}), timeout=12) as r:
            signed = json.load(r)["href"]
        assert signed.split("?")[0] == url
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_CONNECTTIMEOUT=8,
                GDAL_HTTP_TIMEOUT=15,
                GDAL_HTTP_MAX_RETRY=0,
            ),
            rasterio.open("/vsicurl/" + signed) as src,
        ):
            assert src.crs.to_epsg() == 32610
            i, j = src.index(
                *Transformer.from_crs(4326, src.crs, always_xy=True).transform(*GAUGE)
            )
            window = Window(j - 90, i - 90, 181, 181)
            a = src.read(1, window=window, boundless=True, fill_value=1)
            assert a.dtype == np.uint16 and a.shape == (181, 181)
            t = src.window_transform(window)
        with p.open("xb") as f:
            np.savez(
                f,
                qa=a,
                transform=np.array(t),
                window=np.array(list(window.todict().values())),
            )
    print(v["id"], digest(p)[:10], flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    year = sys.argv[2]
    assert year in {"1998", "2006", "2011"}
    cache = Path(sys.argv[1])
    if year != "2011":
        cache = cache / year
        cache.mkdir(exist_ok=True)
    URLS = {
        k: v.replace("2011", year)
        for k, v in URLS.items()
        if k != "elevation.tif" or year == "2011"
    }
    assert cache.is_dir() and not cache.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    logging.disable(logging.CRITICAL)
    for file, url in URLS.items():
        try:
            fetch(cache / file, url)
        except (
            OSError,
            ValueError,
            AssertionError,
            KeyError,
            rasterio.errors.RasterioError,
        ) as e:
            print(file, type(e).__name__, str(e)[:100], flush=True)
    if (cache / "gauge.json").exists():
        gs = json.loads((cache / "gauge.json").read_bytes())["features"]
        print(len(gs), gs[0]["properties"] if gs else "none", flush=True)
    for v in scenes(cache):
        try:
            image(v, cache)
        except (
            OSError,
            ValueError,
            AssertionError,
            KeyError,
            rasterio.errors.RasterioError,
        ) as e:
            print("Missing", v["id"], type(e).__name__, flush=True)
    assert all((cache / f).exists() for f in URLS)
    assert all((cache / (v["id"] + ".npz")).exists() for v in scenes(cache))
