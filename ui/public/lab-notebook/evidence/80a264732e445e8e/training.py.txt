"""Only historical training weather, three longitudinal subareas per creek."""

import csv
import itertools
import json
import sys
from datetime import date, timedelta

import numpy as np
import pyproj
from shapely import transform
from shapely.geometry import box, shape

from gauges_rain import DELTA_INDEX, loc, read, series
from supply import CACHE, fetch, save

NATURAL = ("Cow", "Cottonwood", "Battle")


def pixels(name):
    proj = pyproj.Transformer.from_crs(4326, 5070, always_xy=True)
    inverse = pyproj.Transformer.from_crs(5070, 4326, always_xy=True)
    basin = json.loads((CACHE / (name + "-basin.json")).read_bytes())
    poly = shape(basin["features"][0]["geometry"])
    region = transform(poly, proj.transform, interleaved=False)
    if not region.is_valid:
        region = region.buffer(0)
    left, bottom, right, top = region.bounds
    cuts = [left]
    for target in (1 / 3, 2 / 3):
        lo, hi = left, right
        for _ in range(35):
            mid = (lo + hi) / 2
            part = region.intersection(box(left, bottom, mid, top))
            if part.area < region.area * target:
                lo = mid
            else:
                hi = mid
        cuts.append(mid)
    cuts.append(right)
    for a, b in itertools.pairwise(cuts):
        piece = region.intersection(box(a, bottom, b, top))
        assert abs(piece.area / region.area - 1 / 3) < 1e-8
        center = piece.centroid
        if not piece.contains(center):
            center = piece.representative_point()
        x, y = inverse.transform(center.x, center.y)
        yield round(x, 5), round(y, 5)


def collect():
    ledger = {}
    for name in NATURAL:
        for i, (x, y) in enumerate(pixels(name)):
            url = f"https://daymet.ornl.gov/single-pixel/api/data?lat={y}&lon={x}&vars=prcp,tmin,tmax&years=2018,2019,2020,2021,2022"
            key = name + str(i) + ".csv"
            item = fetch(url, key, 300000)
            print(key, item["status"], item.get("bytes"), flush=True)
            ledger[key] = item
    save("daymet-training.json", ledger)


def history():
    start = date(2018, 1, 1)
    end = date(2022, 12, 31)
    n = (end - start).days + 1
    dates = [start + timedelta(days=i) for i in range(n)]
    gauges, _flags, tally = series("fit")
    grid = np.array([gauges[d] for d in dates])
    rain = np.full((n, 3, 3), np.nan)
    heat = np.full((n, 3, 3), np.nan)
    ledger = read("daymet-training")
    alt = {}
    for c, station in enumerate(NATURAL):
        alt[station] = []
        for z in range(3):
            data = loc(ledger[station + str(z) + ".csv"]).read_text().splitlines()
            assert data[6] == "year,yday,prcp (mm/day),tmax (deg c),tmin (deg c)"
            alt[station].append(float(data[3].split()[1]))
            for row in csv.reader(data[7:]):
                year, yday = map(int, row[:2])
                d = date(year, 1, 1) + timedelta(days=yday - 1)
                j = (d - start).days
                values = list(map(float, row[2:]))
                assert (
                    start <= d <= end
                    and 1 <= yday <= 365
                    and not np.isfinite(rain[j, c, z])
                )
                assert 0 <= values[0] < 700 and -80 < values[2] <= values[1] < 70
                rain[j, c, z] = values[0]
                heat[j, c, z] = (values[1] + values[2]) / 2
    assert [d.isoformat() for d, f in zip(dates, rain) if not np.isfinite(f).all()] == [
        "2020-12-31"
    ]
    out = {"daymet_elevation_m": alt, "usgs_counts": tally, "locations": {}}
    for c, name in enumerate(NATURAL):
        p = rain[:, c]
        basin = p.mean(1)
        q = grid[:, DELTA_INDEX[c]]
        finite = np.isfinite(basin)
        corr = {}
        for lead in range(-2, 4):
            k = np.flatnonzero(finite)
            k = k[(k >= 2) & (k + lead > 0) & (k + lead < n)]
            corr[str(lead)] = float(
                np.corrcoef(basin[k], q[k + lead] - q[k + lead - 1])[0, 1]
            )
        out["locations"][name] = {
            "valid_weather": int(finite.sum()),
            "wet_days_over_25mm": int((basin > 25).sum()),
            "depth_mm_y": (np.nansum(p, axis=0) / 5).tolist(),
            "subzero_precip_fraction": float(
                np.nansum(p[heat[:, c] <= 0]) / np.nansum(p)
            ),
            "corr_rain_vs_flow_change": corr,
        }
    return grid, rain.mean(2), out


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        _, _, summary = history()
        save("training.json", summary)
        for k, v in summary["locations"].items():
            print(k, v)
