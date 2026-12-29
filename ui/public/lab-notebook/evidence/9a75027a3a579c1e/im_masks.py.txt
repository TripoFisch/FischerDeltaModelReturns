"""Visible-water support near modeled river axes using dated NAIP bands."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from functools import lru_cache
from math import ceil

import numpy as np
import rasterio
from scipy.ndimage import label
from scipy.spatial import cKDTree

from im_dates import flight_hashes
from im_geometry import CASES, archive, classification, length, line, register
from im_lock import selected
from im_sources import CRS, MAP, SITE, YEARS, point, read, receipts, save

THRESHOLDS = (-0.10, 0.0, 0.10)
DIST = (5.0, 15.0, 30.0)
MIN_M2 = 100.0


@lru_cache
def files():
    return receipts()


def image_for(site, y):
    grid = read("registry")["grids"][site]
    fn = files()[f"tile-{site}-{y}"][1]
    with rasterio.open(fn) as ds:
        assert ds.crs.to_epsg() == CRS and ds.dtypes == ("uint8",) * 4
        assert ds.width == ds.height == grid["pixels"]
        np.testing.assert_allclose(list(ds.bounds), grid["bounds"], rtol=0, atol=1.0e-5)
        t = ds.transform
        assert t.a > 0 and t.e < 0 and abs(t.a + t.e) < 1e-6
        assert abs(t.b) + abs(t.d) < 1e-10
        assert abs(t.a - grid["width_m"] / ds.width) < 1e-6
        a = ds.read()
    return a, t


def day(site, y):
    prior = json.loads(files()[f"dates-{site}-{y}"][1].read_bytes())
    assert not prior.get("exceededTransferLimit")
    index = sorted(
        {
            datetime.fromtimestamp(q["attributes"]["date"] / 1000, UTC)
            .date()
            .isoformat()
            for q in prior["features"]
        }
    )
    tiles = []
    if y == 2022:
        names = read("flight")["records"][site]["names"]
        tiles = sorted(
            {
                datetime.strptime(q.split("_")[-2], "%Y%m%d").date().isoformat()
                for q in names
            }
        )
    assert all(k.startswith(str(y)) for k in index + tiles)
    return {"index_dates": index, "tile_acquisition_dates": tiles}


def quality(a):
    valid = (a.max(axis=0) > 0) & (a.min(axis=0) < 255)
    std = [float(b[valid].std()) for b in a] if valid.any() else []
    return valid, {
        "valid_fraction": valid.mean(),
        "band_std": std,
        "usable": bool(valid.mean() > 0.90 and min(std) > 1.0),
    }


def verify():
    selected()
    assert flight_hashes() == read("flight")["files"]
    d = files()
    assert len(d) == 36
    assert all(q["status"] == 200 for q, _ in d.values())
    result = {}
    for y in YEARS:
        spec = json.loads(d[f"image-{y}"][1].read_bytes())
        assert (
            spec["name"].endswith(f"NAIP_{y}_4Band")
            and spec["bandCount"] == 4
            and spec["pixelType"] == "U8"
        )
        assert json.loads(d[f"index-{y}"][1].read_bytes())["name"] == "CA"
        for site in SITE:
            a, t = image_for(site, y)
            _, qa = quality(a)
            result.setdefault(site, {})[y] = {"pixel_m": t.a, **day(site, y), **qa}
    save("imagery", {"quality": result, "requests": {k: r for k, (r, p) in d.items()}})
    return result


def wet(a, ok, metres, threshold, minimum=MIN_M2):
    g = a[1].astype(float)
    infrared = a[3].astype(float)
    # Integer products preserve the intended strict threshold at the boundary.
    cover = (g - infrared) * 100.0 > round(100.0 * threshold) * (g + infrared)
    raw = ok & ((g + infrared) > 0) & cover
    labels, n = label(raw, structure=np.ones((3, 3), dtype=bool))
    sizes = np.bincount(labels.ravel(), minlength=n + 1)
    keep = sizes >= ceil(minimum / metres**2)
    keep[0] = False
    return keep[labels], {"unfiltered": int(raw.sum()), "components": int(keep.sum())}


class Grid:
    def __init__(self, mask, t):
        self.t = t
        self.height, self.width = mask.shape
        iy, ix = np.nonzero(mask)
        x, y = t * (ix + 0.5, iy + 0.5)
        self.water = cKDTree(np.column_stack((x, y))) if len(ix) else None

    def sample(self, points):
        arrays = [np.array(p) for p in points]
        if not arrays:
            return []
        lon, lat = np.stack(arrays).T
        x, y = MAP.transform(lon.tolist(), lat.tolist())
        x, y = np.asarray(x), np.asarray(y)
        i, j = (~self.t) * (x, y)
        inside = (i >= 0) & (i < self.width) & (j >= 0) & (j < self.height)
        if self.water is None:
            dist = np.full(len(x), np.inf)
        else:
            dist = self.water.query(np.column_stack((x, y)), workers=1)[0]
        return [
            None if not ok else float(d) if np.isfinite(d) else "dry"
            for d, ok in zip(dist, inside, strict=True)
        ]


def stats(values):
    active = [v for v in values if v is not None]
    good = [v for v in active if v != "dry"]
    d = {
        "n": len(values),
        "in_frame": len(active),
        "no_wet_pixels": len(active) - len(good),
    }
    for m in DIST:
        d["within_" + str(int(m))] = sum(x <= m for x in good)
    if good:
        d.update(
            median_m=np.median(good), p90_m=np.quantile(good, 0.9), maximum_m=max(good)
        )
    return d


def local_samples(key, base="registered_m"):
    station = register(key, base)
    if station is None:
        return None
    k, origin = station
    axis = line(k)
    axis_points = []
    extrapolated = 0
    for delta in range(-400, 401, 10):
        at = origin + delta
        if 0 <= at <= min(length(k), axis.length):
            axis_points.append(axis.point_at(at))
            extrapolated += int(at < axis.chainage[0])
    offsets = []
    for r in archive()[key]:
        _, at = classification(key, r, base)
        if at is not None:
            offsets.append(at)
    return {
        "gauge": axis.point_at(origin),
        "axis": axis_points,
        "extrapolated": extrapolated,
        "offsets": [axis.point_at(a) for a in offsets],
        "unique": [axis.point_at(a) for a in sorted(set(offsets))],
    }


def site_scores(grid, key):
    vals = {"marker_m": grid.sample([point(key)])[0]}
    for base in ("registered_m", "closest_m"):
        group = local_samples(key, base)
        if group is None:
            continue
        vals[base] = {
            "gauge_m": grid.sample([group["gauge"]])[0],
            "extrapolated": group["extrapolated"],
        }
        for typ in ("axis", "offsets", "unique"):
            vals[base][typ] = stats(grid.sample(group[typ]))
    return vals


def score(grid, site):
    contacts = {}
    for key, item in read("handoffs")["records"].items():
        d = grid.sample([item["outlet"], item["inlet"]])
        if d != [None, None]:
            contacts[key] = d
    return {
        "stations": {
            key: site_scores(grid, key) for key, place in CASES.items() if place == site
        },
        "connections": contacts,
    }


def challenge():
    from affine import Affine

    grid = np.zeros((4, 24, 24), dtype=np.uint8)
    grid[1] = 80
    grid[3] = 120
    grid[1, 1:11, 1:11] = 121
    grid[1, 20, 20] = 125
    ok = quality(grid)[0]
    m, k = wet(grid, ok, 1.0, 0.0)
    assert m.sum() == 100 and k["unfiltered"] == 101 and k["components"] == 1
    assert not wet(grid, ok, 1.0, 0.10)[0].any()
    for key in CASES:
        x, y = MAP.transform(*point(key))
        t = Affine(1, 0, x - 1.5, 0, -1, y + 1.5)
        assert Grid(m, t).sample([point(key)])[0] < 1.0e-5
        assert Grid(m & False, t).sample([point(key)])[0] == "dry"
        assert Grid(m, t).sample([(0.0, 0.0)]) == [None]
    return {"filter_100m2": True, "dry": True, "outside": True, "centered": len(CASES)}


def run():
    save("checks", challenge())
    qa = verify()
    for y in YEARS:
        report = {}
        for k in SITE:
            report[k] = {}
            if not qa[k][y]["usable"]:
                continue
            a, t = image_for(k, y)
            ok, _ = quality(a)
            for thresh in THRESHOLDS:
                mask, stats0 = wet(a, ok, t.a, thresh)
                g = Grid(mask, t)
                report[k][str(thresh)] = {
                    "wet": int(mask.sum()),
                    **stats0,
                    **score(g, k),
                }
        save("support-" + str(y), report)
        print(y, "assessed", len(report))


if __name__ == "__main__":
    run()
