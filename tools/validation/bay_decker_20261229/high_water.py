"""Repeat the earlier section survey above 1 m without including land across levees."""

from os import environ
from pathlib import Path

import numpy as np
import rasterio
import shapely as sh
from bay_channel_shapes_20261228.survey import curve
from flow_truth import channels

from decker_io import DATES, HOME, ROOT, read, save


def transect(z, d, stage, width, reference=None):
    wet = np.isfinite(z) & (z < stage)
    if not wet.any():
        return None
    k = int(np.argmin(np.where(wet, abs(d), np.inf)))
    if abs(d[k]) > width * 0.25:
        return None
    a = b = k
    while a > 0 and wet[a - 1]:
        a -= 1
    while b < len(z) - 1 and wet[b + 1]:
        b += 1
    if a == 0 or b == len(z) - 1 or not np.isfinite(z[[a - 1, b + 1]]).all():
        return None
    if reference is True:
        return np.linspace(a, b + 1, 4)[1:3]
    h = stage - z[a : b + 1].astype(float)
    n = len(h)
    edges = np.linspace(0, n, 4)
    if reference is not None:
        edges[1:3] = reference - a
        if not np.all(np.diff(edges) > 0):
            return None

    def shares(x):
        acc = np.r_[0, x.cumsum()]
        y = np.diff(np.interp(edges, np.arange(n + 1), acc))
        return y / y.sum()

    return np.r_[5 * n, shares(h), shares(h ** (5 / 3))]


def survey(style=None):
    old = read(Path(environ["SHAPE"]) / "sections.json")["EMM"]
    meta, line = channels()[495]
    width = meta["width_m"]
    stations = np.linspace(0.025, 0.975, 20) * line.length
    points = sh.get_coordinates(line.interpolate(stations))
    s, theta, _ = curve(line, width)
    theta = np.interp(stations, s, theta)
    d = np.arange(-np.ceil(width / 10) * 20, np.ceil(width / 10) * 20 + 5, 5)
    cross = np.c_[-np.sin(theta), np.cos(theta)]
    xy = points[:, None, :] + cross[:, None, :] * d[None, :, None]
    # Read only a small UTM window around Decker, at original pixel centres.
    with rasterio.open(
        "zip://" + str(ROOT / "input/dem.zip") + "!dem_delta_10m_20250312.tif"
    ) as dem:
        assert dem.crs.to_epsg() == 26910 and dem.xy(0, 0) == (561980.0, 4297610.0)
        i = np.rint((4297610 - xy[:, :, 1]) / 10).astype(int)
        j = np.rint((xy[:, :, 0] - 561980) / 10).astype(int)
        y, x = i.min(), j.min()
        tile = dem.read(1, window=((y, i.max() + 1), (x, j.max() + 1)))
        z = tile[i - y, j - x]
        z = np.where(abs(z) < 200, z, np.nan)
    levels = np.linspace(0, 2.5, 21) if style is None else np.linspace(0, 3.0, 25)
    data = np.full((len(levels), len(points), 7), np.nan)
    for row, level in enumerate(levels):
        for k, bed in enumerate(z):
            if style == "anchored":
                cuts = transect(bed, d, 1.0, width, True)
                result = None if cuts is None else transect(bed, d, level, width, cuts)
            else:
                result = transect(bed, d, level, width)
            if result is not None:
                data[row, k] = result
            if level == 1 or (level == 0 and style != "anchored"):
                ref = old[str(int(level))]["transects"][k]
                assert (ref is None) == (result is None)
                if ref:
                    expected = [ref["width"], *ref["area"], *ref["conveyance"]]
                    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-14)
    valid = np.isfinite(data[:, :, 0])
    common = valid.all(0)
    outside = {}
    for c in DATES:
        with np.load(HOME / f"{c}-stage.npz") as f:
            outside[c] = int(
                ((f["stage"] < levels[0]) | (f["stage"] > levels[-1])).sum()
            )
    supported = bool(common.sum() >= 10 and max(outside.values()) == 0)
    if style:
        supported &= np.array_equal(valid[8], common)
    profile = []
    if supported:
        for level, v in zip(levels, data[:, common], strict=True):
            z = np.median(v, axis=0)
            profile.append(
                {
                    "stage": level,
                    "width": z[0],
                    "area": (z[1:4] / z[1:4].sum()).tolist(),
                    "conveyance": (z[4:] / z[4:].sum()).tolist(),
                }
            )
    save(
        (style or "elevations") + ".json",
        {
            "projected_distances_m": stations.tolist(),
            "levels": levels.tolist(),
            "counts": valid.sum(1).tolist(),
            "common": np.flatnonzero(common).tolist(),
            "out_of_range": outside,
            "supported": supported,
            "profile": profile,
        },
    )
    print(
        valid.sum(1), "common", common.sum(), "outside", outside, "supported", supported
    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        for choice in sys.argv[1:]:
            assert choice in ("moving", "anchored")
            survey(choice)
    else:
        survey()
