"""Retrieve only public crop strips, without persisting signed URLs."""

from urllib.parse import urlencode
from urllib.request import urlopen
import json, logging, sys
from time import sleep
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window
from pyproj import Transformer
import numpy as np
from field_sources import CACHE, HERE, read, sha
from orthoindex import request

SIGN = "https://planetarycomputer.microsoft.com/api/sas/v1/sign?"


def extract(item):
    p = item["properties"]
    yr = p["naip:year"]
    assert yr in (2018, 2020, 2022) and p["proj:epsg"] == 26910 and p["gsd"] == 0.6
    assert p["naip:state"] == "ca" and 6 <= int(p["datetime"][5:7]) <= 9
    band = item["assets"]["image"]
    uri = band["href"]
    assert (
        uri.startswith("https://naipeuwest.blob.core.windows.net/naip/")
        and "?" not in uri
    )
    assert [i["common_name"] for i in band["eo:bands"]] == [
        "red",
        "green",
        "blue",
        "nir",
    ]
    path = CACHE / f"ortho-{yr}.npz"
    pose = Affine(*p["proj:transform"])
    bounds = read(HERE / "frame.json")["positions"]["metres"]
    assert bounds[0][1] == bounds[1][1]
    left, right = bounds[0][0] - 15, bounds[1][0] + 15
    south, north = bounds[0][1] - 550, bounds[0][1] + 550
    tr = Transformer.from_crs(32610, 26910, always_xy=True)
    x0, y0 = ~pose * tr.transform(left, north)
    x1, y1 = ~pose * tr.transform(right, south)
    i, j, r, c = map(int, [np.floor(y0), np.floor(x0), np.ceil(y1), np.ceil(x1)])
    assert (
        0 < i < r < p["proj:shape"][0]
        and 0 < j < c < p["proj:shape"][1]
        and (r - i) * (c - j) < 1500000
    )
    w = Window(j, i, c - j, r - i)
    local = pose * Affine.translation(j, i)
    if not path.exists():
        assert "fetch" in sys.argv
        sleep(0.7)
        with urlopen(SIGN + urlencode(dict(href=uri)), timeout=20) as fd:
            signed = json.load(fd)["href"]
        assert signed.split("?")[0] == uri
        with (
            rasterio.Env(
                GDAL_HTTP_CONNECTTIMEOUT=9,
                GDAL_HTTP_TIMEOUT=20,
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_CACHEMAX=50000000,
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            ),
            rasterio.open("/vsicurl/" + signed) as src,
        ):
            assert (
                src.count == 4 and src.transform == pose and src.crs.to_epsg() == 26910
            )
            assert src.dtypes == ("uint8",) * 4 and max(src.block_shapes[0]) <= 1024
            assert src.window_transform(w) == local
            a = src.read(window=w)
            if a.shape != (4, r - i, c - j):
                raise ValueError("Incomplete window")
            ok = (
                src.dataset_mask(window=w) > 0
                if src.nodata is not None
                else np.any(a != 0, axis=0)
            )
            with path.open("xb") as f:
                np.savez_compressed(
                    f, data=a, valid=ok, transform=list(local), origin=item["id"]
                )
    with np.load(path, allow_pickle=False) as src:
        assert (
            np.array_equal(src["transform"], list(local))
            and str(src["origin"]) == item["id"]
        )
        data, ok = src["data"], src["valid"]
        assert (
            data.shape == (4, r - i, c - j)
            and ok.shape == data.shape[1:]
            and ok.dtype == bool
        )
    return (
        data,
        ok,
        local,
        dict(
            id=item["id"],
            date=p["datetime"],
            sha256=sha(path),
            url=uri,
            resolution=0.6,
            epsg=26910,
            window=[j, i, c - j, r - i],
            valid=int(ok.sum()),
        ),
    )


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    items, _ = request()
    for item in items:
        try:
            _, _, _, r = extract(item)
            print(r["date"], r["window"], r["valid"], flush=True)
        except (ValueError, OSError, AssertionError, RuntimeError, KeyError) as exc:
            print(
                item["id"], type(exc).__name__, getattr(exc, "code", None), flush=True
            )
            break
