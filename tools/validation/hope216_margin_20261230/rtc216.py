"""Read only the public 300 by 198 RTC samples on the matched floodplain."""

from urllib.request import Request, urlopen
from urllib.parse import urlencode
import json, logging, sys
from time import sleep

import numpy as np
import rasterio
from rasterio.windows import Window

from sources216 import CACHE, HERE, read, digest
from pairs216 import select
from images216 import FRAME
from fetch import SIGN

PREFIX = "https://sentinel1euwestrtc.blob.core.windows.net/sentinel1-grd-rtc/"
DOC = "https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-1-rtc"


def document():
    p = CACHE / "radar-catalog.json"
    if not p.exists():
        assert "fetch" in sys.argv
        with urlopen(Request(DOC), timeout=13) as fd:
            raw = fd.read(1_000_000)
        assert len(raw) < 1_000_000 and b"sig=" not in raw.lower()
        with p.open("xb") as stream:
            stream.write(raw)
    return read(p)


def match(include=False):
    existing = read(HERE / "pairs.json")
    for item, t, o, state, other in select()[-1]:
        if o != 42:
            continue
        row = existing["receipts"][item["id"]]
        if row["eligible"] or include:
            assert row["height"]["supported"] and state == "descending"
            yield item, row


def path(item, band):
    return CACHE / (item["id"] + "-" + band + ".npz")


def read_window(item, band):
    target = path(item, band)
    asset = item["assets"][band]
    url = asset["href"]
    assert (
        url.startswith(PREFIX)
        and "?" not in url
        and asset["type"].endswith("cloud-optimized")
    )
    props = item["properties"]
    assert props["proj:epsg"] == 32610
    # The two sensors have a half-cell registration shift. Take the nearest
    # radar centre, consistently choosing the east and south at a tie.
    x, y = FRAME["affine"][2] + 40 * 30 + 5, FRAME["affine"][5] - 57 * 30 - 5
    if not target.exists():
        if "fetch" not in sys.argv:
            raise FileNotFoundError(item["id"])
        with urlopen(SIGN + "?" + urlencode(dict(href=url)), timeout=12) as fd:
            temporary = json.load(fd)["href"]
        assert temporary.split("?")[0] == url
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_CONNECTTIMEOUT=8,
                GDAL_HTTP_TIMEOUT=18,
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_CACHEMAX=96000000,
            ),
            rasterio.open("/vsicurl/" + temporary) as src,
        ):
            assert src.crs.to_epsg() == 32610 and src.res == (10, 10)
            assert (
                src.count == 1 and src.dtypes[0] == "float32" and src.nodata == -32768
            )
            assert max(src.block_shapes[0]) <= 1024
            assert list(src.transform) == props["proj:transform"]
            i, j = src.index(x, y)
            win = Window(j, i, 300, 198)
            u, v = src.xy(i, j)
            values = src.read(1, window=win)
            assert values.shape == (198, 300)
        with target.open("xb") as out:
            np.savez_compressed(
                out, data=values, at=np.array([i, j]), delta=np.array([u - x, v - y])
            )
        sleep(0.6)
    with np.load(target, allow_pickle=False) as f:
        a = f["data"]
        assert (
            a.shape == (198, 300)
            and f["at"].shape == (2,)
            and np.max(abs(f["delta"])) <= 5
        )
        receipt = dict(
            sha256=digest(target),
            start=f["at"].tolist(),
            offset=f["delta"].tolist(),
            checksum=asset["file:checksum"],
            href=url,
        )
        return a, receipt


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    data = document()
    print(data["description"][:750])
    for item, row in match("all" in sys.argv):
        for name in ("vv", "vh"):
            try:
                a, meta = read_window(item, name)
                v = a[(a != -32768) & np.isfinite(a)]
                print(
                    row["utc"][:10],
                    name,
                    len(v),
                    meta["offset"],
                    np.round(np.percentile(v, [1, 50, 99]), 5),
                    flush=True,
                )
            except (OSError, ValueError, RuntimeError, AssertionError) as e:
                print(
                    row["utc"][:10],
                    type(e).__name__,
                    getattr(e, "code", None),
                    flush=True,
                )
                if getattr(e, "code", None) == 429:
                    break
