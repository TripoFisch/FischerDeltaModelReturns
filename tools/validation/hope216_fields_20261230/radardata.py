"""Small, dual-polarization gamma-naught strips on the anchored field."""

from urllib.parse import urlencode
from urllib.request import urlopen
from time import sleep
import logging, sys, json
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window
from field_sources import CACHE, read, HERE, sha
from radartimes import eligible
from orthostrips import SIGN

PREFIX = "https://sentinel1euwestrtc.blob.core.windows.net/sentinel1-grd-rtc/"


def extract(item, band):
    asset = item["assets"][band]
    uri = asset["href"]
    assert (
        uri.startswith(PREFIX)
        and "?" not in uri
        and "gamma naught" in asset["description"]
    )
    assert band in ("vv", "vh") and asset["type"].endswith("cloud-optimized")
    ref = item["properties"]
    pose = Affine(*ref["proj:transform"])
    assert ref["proj:epsg"] == 32610 and pose.a == 10.0 and pose.e == -10.0
    window = Affine(10.0, 0.0, 616670.0, 0.0, -10.0, 4281560.0)
    left, top = ~pose * (window.c, window.f)
    assert left == int(left) and top == int(top)
    win = Window(int(left), int(top), 41, 124)
    path = CACHE / (item["id"] + "-edge-" + band + ".npz")
    if not path.exists():
        assert "fetch" in sys.argv
        sleep(0.65)
        with urlopen(SIGN + urlencode(dict(href=uri)), timeout=16) as fd:
            link = json.load(fd)["href"]
        assert link.split("?")[0] == uri
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_CONNECTTIMEOUT=9,
                GDAL_HTTP_TIMEOUT=18,
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_CACHEMAX=64000000,
            ),
            rasterio.open("/vsicurl/" + link) as src,
        ):
            assert (
                src.count == 1
                and src.transform == pose
                and src.crs.to_epsg() == 32610
                and src.nodata == -32768
            )
            assert (
                max(src.block_shapes[0]) <= 1024
                and src.window_transform(win) == window
                and src.dtypes == ("float32",)
            )
            a = src.read(1, window=win)
            assert a.shape == (124, 41)
            with path.open("xb") as out:
                np.savez_compressed(out, data=a, window=list(window), epsg=32610)
    with np.load(path, allow_pickle=False) as src:
        a = src["data"]
        assert (
            a.shape == (124, 41)
            and int(src["epsg"]) == 32610
            and np.array_equal(src["window"], list(window))
        )
    valid = np.isfinite(a) & (a > 0)
    return (
        a,
        valid,
        dict(
            url=uri,
            transform=list(window),
            window=[int(left), int(top), 41, 124],
            sha256=sha(path),
            valid=int(valid.sum()),
        ),
    )


def sequence():
    chosen, links = eligible()
    assert read(HERE / "radar-days.json") == chosen
    for track, rows in chosen["selected"].items():
        for key, entry in rows.items():
            if entry is not None:
                yield track, key, links[entry["id"]]


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    for track, key, item in sequence():
        try:
            print(
                track,
                key,
                [extract(item, k)[2]["valid"] for k in ("vv", "vh")],
                flush=True,
            )
        except (ValueError, OSError, RuntimeError, AssertionError, KeyError) as exc:
            print(type(exc).__name__, getattr(exc, "code", None), flush=True)
            break
