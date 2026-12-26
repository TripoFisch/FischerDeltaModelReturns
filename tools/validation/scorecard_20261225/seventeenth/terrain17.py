"""Use NOAA CUDEM subcell elevations on the existing parent grid."""

import sys
from pathlib import Path

import floodplain
import numpy as np
import tifffile
from scipy.ndimage import label
from support import DATA

TILE = "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NCEI_ninth_Topobathy_2014_8483/northeast_sandy/ncei19_n40x75_w074x25_2015v1.tif"
PATH = DATA / "seventeenth" / "island.npz"


def extract(filename):
    import rasterio
    from rasterio.warp import Resampling, reproject

    with (
        rasterio.open(filename) as tile,
        tifffile.TiffFile(DATA / "seventh/harbor.tif") as f,
    ):
        meta = f.geotiff_metadata
        x0, y0 = meta["ModelTiepoint"][3:5]
        sx, sy, _ = meta["ModelPixelScale"]
        assert tile.crs.to_epsg() == 5498 and tile.tags()["AREA_OR_POINT"] == "Area"
        assert "NAVD88" in tile.tags()["TIFFTAG_IMAGEDESCRIPTION"]
        # Rebin cell areas once. Both outer grids use the same elevations.
        a = np.full(f.asarray().shape, -99999.0, dtype="float32")
        reproject(
            rasterio.band(tile, 1),
            a,
            src_nodata=tile.nodata,
            dst_transform=rasterio.transform.from_origin(x0, y0, sx, sy),
            dst_crs=tile.crs,
            dst_nodata=-99999.0,
            resampling=Resampling.average,
        )
        x = x0 + sx * (0.5 + np.arange(a.shape[1]))
        y = y0 - sy * (0.5 + np.arange(a.shape[0]))
        a[
            (x[None, :] < -74.25)
            | (x[None, :] >= -74.0)
            | (y[:, None] < 40.5)
            | (y[:, None] >= 40.69)
        ] = -99999.0
        assert (a > -500).sum() > 150000
        np.savez_compressed(PATH, bed=a, x=x, y=y)


def raster(scale, n, m, mode):
    with tifffile.TiffFile(DATA / "seventh/harbor.tif") as f:
        meta = f.geotiff_metadata
        i = int((meta["ModelTiepoint"][4] - 40.7) / meta["ModelPixelScale"][1])
        crop = np.s_[i : i + n * scale, scale : (m + 1) * scale]
        original = f.asarray()[crop][::-1]
    with np.load(PATH) as t:
        x = t["x"][crop[1]]
        y = t["y"][crop[0]][::-1]
        q = t["bed"][crop][::-1]
    change = q > -500
    if mode == "west":
        change &= x[None, :] < -74.1
    elif mode == "narrows":
        change &= x[None, :] >= -74.1
    elif mode == "control":
        change[:] = False
    else:
        assert mode in ("island", "tile")
    z = np.where(change, q, original)
    if mode in ("island", "west"):
        from passage17 import restore

        new = restore(x, y, z)
        change |= new != z
        z = new
    return x, y, z, change


def blocks(z, scale):
    return (
        z.reshape(len(z) // scale, scale, z.shape[1] // scale, scale)
        .transpose(0, 2, 1, 3)
        .reshape(-1, scale, scale)
    )


def route(x, y, z):
    # Test both paths separately, excluding the other side of the island.
    tests = {}
    for name, band, ends in [
        ("kill", (x < -74.134) & (x > -74.28), [(-74.258, 40.497), (-74.159, 40.64)]),
        (
            "narrows",
            (x > -74.091) & (x < -74.025),
            [(-74.05, 40.565), (-74.055, 40.66)],
        ),
        ("kull", (x < -74.05) & (x > -74.164), [(-74.153, 40.64), (-74.065, 40.647)]),
    ]:
        region = (
            (y[:, None] > (0.62 + 40 if name == "kull" else 40.49))
            & (y[:, None] < 40.67)
            & band[None, :]
        )
        pts = []
        for lon, lat in ends:
            d = (0.76 * (x[None, :] - lon)) ** 2 + (y[:, None] - lat) ** 2
            ix = int(np.argmin(np.where(region & (d < 0.011**2), z, np.inf)))
            pts.append(ix)
        lo, hi = -30.0, 8.0
        for _ in range(12):
            mid = 0.5 * (lo + hi)
            ids, _ = label(region & (z <= mid))
            if ids.flat[pts[0]] and ids.flat[pts[0]] == ids.flat[pts[1]]:
                hi = mid
            else:
                lo = mid
        tests[name] = [round(hi, 3), *[round(float(z.flat[p]), 2) for p in pts]]
    return tests


def pack(cfg, scale, scheme, mode):
    m = cfg["nx"]
    n = cfg["ny"]
    x, y, z, mask = raster(scale, n, m, mode)
    b = blocks(z, scale)
    d = -b.mean((1, 2))
    wet = np.asarray(cfg["active"])
    # Newly resolved narrow channels can cross a block whose average ground
    # level is high. Retain one shared signed flux through each open face.
    candidate = wet | (blocks(mask, scale).any((1, 2)) & (b.min((1, 2)) < 0.0))
    g, _ = label(candidate.reshape(n, m))
    enabled = g.ravel() == g.flat[cfg["open"][0]]
    assert np.all(enabled[wet])
    terrain = [a.ravel().tolist() if enabled[j] else None for j, a in enumerate(b)]
    ridges = []
    pairs = []
    for k in np.flatnonzero(enabled):
        for l in (k + 1, k + m):
            if l >= len(b) or (l == k + 1 and not l % m) or not enabled[l]:
                continue
            a, c = (b[k, :, -1], b[l, :, 0]) if l == k + 1 else (b[k, -1], b[l, 0])
            ridges.append(np.maximum(a, c).tolist())
            pairs.append((int(k), int(l)))
    info = {
        "replaced": int(mask.sum()),
        "added": int(enabled.sum() - wet.sum()),
        "faces": len(pairs),
        "path": route(x, y, z),
    }
    return {
        "active": enabled.tolist(),
        "depth": d.tolist(),
        "terrain": terrain,
        "ridges": ridges,
        "field": floodplain.wind_field(scale, cfg, pairs)
        if scheme == "field"
        else None,
    }, info


if __name__ == "__main__":
    import inlet

    if len(sys.argv) > 1:
        extract(Path(sys.argv[1]))
    for scale in (5, 8):
        cfg, _ = inlet.domain(scale, "banks", -73.905)
        for mode in ("control", "tile", "island"):
            f, d = pack(cfg, scale, "faces", mode)
            print(scale, mode, d)
            if mode == "control":
                old = floodplain.pack(cfg, scale, "faces")
                assert f["ridges"] == old["ridges"] and f["terrain"] == old["terrain"]
