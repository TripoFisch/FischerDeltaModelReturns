"""Separate orthophoto chips at each unique apparent waterway discontinuity."""

import sys, json, logging
from time import sleep
from urllib.parse import urlencode
from urllib.request import urlopen
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window
from pyproj import Transformer
import numpy as np
from orthostrips import SIGN, request
from field_sources import CACHE, sha
from junctions import locate


def sources():
    route, _ = locate()
    data, _ = request()
    for k, item in enumerate(route):
        if item.segment().length < 1.0e-4:
            continue
        center = item.segment().interpolate(0.5, normalized=True)
        for scene in data:
            yield k, item, center, scene


def read_tile(k, center, item):
    p = item["properties"]
    y = p["naip:year"]
    assert p["proj:epsg"] == 26910 and p["gsd"] == 0.6 and y in (2018, 2020, 2022)
    a = item["assets"]["image"]
    uri = a["href"]
    assert (
        uri.startswith("https://naipeuwest.blob.core.windows.net/naip/")
        and "?" not in uri
    )
    assert [v["common_name"] for v in a["eo:bands"]] == ["red", "green", "blue", "nir"]
    pose = Affine(*p["proj:transform"])
    x, z = ~pose * Transformer.from_crs(32610, 26910, always_xy=True).transform(
        center.x, center.y
    )
    size = 120
    i, j = int(z) - size, int(x) - size
    n = 2 * size
    assert i > 0 and j > 0 and i + n < p["proj:shape"][0] and j + n < p["proj:shape"][1]
    path = CACHE / f"junction-{k}-{y}.npz"
    local = pose * Affine.translation(j, i)
    if not path.exists():
        assert "fetch" in sys.argv
        sleep(0.65)
        with urlopen(SIGN + urlencode(dict(href=uri)), timeout=18) as stream:
            signed = json.load(stream)["href"]
        assert signed.split("?")[0] == uri
        with (
            rasterio.Env(
                GDAL_HTTP_CONNECTTIMEOUT=9,
                GDAL_HTTP_TIMEOUT=18,
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_CACHEMAX=48000000,
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            ),
            rasterio.open("/vsicurl/" + signed) as src,
        ):
            assert (
                src.crs.to_epsg() == 26910
                and src.count == 4
                and src.transform == pose
                and src.dtypes == ("uint8",) * 4
            )
            win = Window(j, i, n, n)
            assert (
                max(src.block_shapes[0]) <= 1024 and src.window_transform(win) == local
            )
            img = src.read(window=win)
            assert img.shape == (4, n, n)
            with path.open("xb") as f:
                np.savez_compressed(
                    f, data=img, transform=list(local), origin=item["id"]
                )
    with np.load(path, allow_pickle=False) as packed:
        assert str(packed["origin"]) == item["id"] and np.array_equal(
            packed["transform"], list(local)
        )
        image = packed["data"]
    return image, local, dict(url=uri, year=y, window=[j, i, n, n], sha256=sha(path))


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    for k, arm, mid, scene in sources():
        try:
            print(k, read_tile(k, mid, scene)[-1]["year"], flush=True)
        except (OSError, RuntimeError, AssertionError, ValueError, KeyError) as exc:
            print(type(exc).__name__, getattr(exc, "code", None), flush=True)
            break
