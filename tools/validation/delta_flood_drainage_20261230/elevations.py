"""Read a small window from the public bare-earth raster, never a full tile."""

import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import rasterio
from catalog import DATA, query
from pyproj import Transformer
from rasterio.windows import from_bounds

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    p = Path(sys.argv[1])
    assert p.is_dir() and not p.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    source = json.loads((p / "dem.json").read_bytes())["items"][0]
    url = source["downloadURL"]
    assert (
        url.startswith("https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/")
        and url.endswith(".tif")
        and "?" not in url
    )
    if not (p / "bare.npz").exists():
        with urlopen(Request(url, headers={"Range": "bytes=0-255"}), timeout=10) as a:
            assert a.status == 206
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_CONNECTTIMEOUT=8,
                GDAL_HTTP_TIMEOUT=15,
                GDAL_HTTP_MAX_RETRY=0,
            ),
            rasterio.open("/vsicurl/" + url) as r,
        ):
            print(
                r.crs,
                r.shape,
                r.res,
                r.block_shapes,
                r.units,
                r.tags(),
                r.nodata,
                flush=True,
            )
            assert r.crs.to_epsg() in (26910, 32610) and r.res == (1, 1)
            tr = Transformer.from_crs(32610, r.crs, always_xy=True)
            lon, lat = tr.transform(616395, 4280900)
            w = (
                from_bounds(lon - 15, lat - 50, lon + 3015, lat + 2010, r.transform)
                .round_offsets()
                .round_lengths()
            )
            assert w.width * w.height < 7000000
            assert r.block_shapes[0][1] <= 2048
            x = r.read(1, window=w, masked=True).filled(np.nan)
            print(w, x.shape, np.isfinite(x).sum(), flush=True)
            with (p / "bare.npz").open("xb") as f:
                np.savez(
                    f,
                    z=x,
                    affine=np.array(r.window_transform(w)),
                    epsg=r.crs.to_epsg(),
                    window=np.array(list(w.todict().values())),
                )
    if not (p / "lidar.json").exists():
        with urlopen(query(DATA["lidar"]), timeout=22) as a:
            body = a.read(5000000)
        assert len(body) < 5000000 and "items" in json.loads(body)
        with (p / "lidar.json").open("xb") as f:
            f.write(body)
    v = json.loads((p / "lidar.json").read_bytes())
    print(v["total"], [x["title"] for x in v["items"][:3]])
