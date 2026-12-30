"""Occurrence in the New Hope reclamation district, independent of block support."""

import json
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_propagation, generate_binary_structure
import rasterio
from rasterio.windows import from_bounds
import shapely

from polygon import services, url
from compare import (
    report,
    sha,
    tr,
    back,
    imagery,
    IDS,
    POS,
    HERE,
    ROOT,
    scale,
    z,
    inside,
)
from frame import block, level, prepare, START
from fields import geometry
from terrain import x, y, water


def grid(mask_lon, mask_lat):
    i = np.floor((mask_lon - block.lon0) * scale / block.dx).astype(int)
    j = np.floor((mask_lat - block.lat0) * imagery.KY / block.dx).astype(int)
    return np.where(
        (i >= 0) & (j >= 0) & (i < block.nx) & (j < block.ny), i + j * block.nx, -1
    )


def landsat(date, clock, rect):
    stage = Path(imagery.root)
    stem = clock["item"]
    f = stage / (stem + ".tif")
    assert sha(f) == clock["sha256"] and date in clock["acquisition"]
    with rasterio.open(f) as src:
        assert src.crs.to_epsg() == 32610 and src.res == (30.0, 30.0)
        win = from_bounds(*rect, src.transform)
        assert max(abs(c - round(c)) for c in win.todict().values()) < 1e-6
        band = src.read(1, window=win)
        ok = (band & 59) == 0
        return ok, (band & 128) != 0


def clip(shape, lon, lat):
    return shapely.contains_xy(shape, lon, lat)


def run():
    assert __debug__
    response = json.loads((ROOT / "county.geojson").read_bytes())
    assert len(response["features"]) == 1
    f = response["features"][0]
    source = f["properties"]
    assert source["RD_NUMBER"] == 348 and source["RD_PLACE"] == "NEW HOPE"
    district = shapely.geometry.shape(f["geometry"])
    assert district.is_valid and district.geom_type == "Polygon"
    polygon = shapely.transform(district, tr.transform, interleaved=False)
    # All four image grids have the same lower-left edge modulo 30 metres.
    a, b, c, d = polygon.bounds
    box = (630015, 4227015, 642015, 4237015 - 10)
    assert box[0] < a and box[1] < b and box[2] > c and box[3] > d
    assert (box[3] - box[1]) % 30 == 0 and (box[2] - box[0]) % 30 == 0
    xs = np.arange(box[0] + 15, box[2], 30)
    ys = np.arange(box[3] - 15, box[1], -30)
    u, v = np.meshgrid(xs, ys)
    lon, lat = back.transform(u, v)
    member = clip(polygon, u, v)
    model = np.isin(grid(lon, lat), IDS)
    info, obs, _ = prepare()
    h = level(geometry()[1][0], obs[START][0])
    assert 1 < h < 2.5
    earlier = json.loads(
        (HERE.parent / "new_hope_events_20261230/baseline.json").read_bytes()
    )
    photos = json.loads(
        (HERE.parent / "new_hope_events_20261230/imagery.json").read_bytes()
    )
    records = {r["acquisition"][:10]: r for r in earlier["earlier"] + photos["scenes"]}
    dates = ["1985-09-26", "1985-11-06", "1986-03-21", "1986-05-24"]
    q = {day: landsat(day, records[day], box) for day in dates}
    assert q[START][0].shape == u.shape and member.any()
    survey = json.loads((HERE / "points.json").read_bytes())
    out = dict(
        district=source,
        source_url=url("county"),
        item_id=services["county"][0],
        source_sha256=sha(ROOT / "county.geojson"),
        mirror_url=url("mirror"),
        mirror_count=len(
            json.loads((ROOT / "mirror.geojson").read_bytes())["features"]
        ),
        stage_m=h,
        area_m2=polygon.area,
        cell_inside_count=int(clip(district, *imagery.CORNERS.T).sum()),
        pixel_m2=900,
        observations={d: records[d]["sha256"] for d in dates},
        regions={},
        previous=sha(HERE.parent / "new_hope_events_20261230/baseline.json"),
        sites={
            a["id"]: bool(clip(district, a["lon"], a["lat"]))
            for a in survey["inside_window"]
        },
        breach_inside=bool(clip(district, *POS)),
        breach_to_boundary_m=polygon.exterior.distance(
            shapely.Point(*tr.transform(*POS))
        ),
    )
    on_terrain = clip(district, x, y) & ~water
    rr = np.floor((38.27 - lat) / 0.0001).astype(int)
    cc = np.floor((lon + 121.51) / 0.0001).astype(int)
    valid = (rr >= 0) & (cc >= 0) & (rr < z.shape[0]) & (cc < z.shape[1])
    sample = lambda a: np.where(
        valid, a[rr.clip(0, z.shape[0] - 1), cc.clip(0, z.shape[1] - 1)], False
    )
    scenarios = {}
    for offset in (-0.2, 0.0, 0.2):
        area = (z < h + offset) & on_terrain
        for k in [1, 2]:
            linked = binary_propagation(
                area & inside, mask=area, structure=generate_binary_structure(2, k)
            )
            assert np.all(~linked | area)
            scenarios[f"{4 * k}_{offset:+.1f}"] = sample(linked)
    before, _, mid, end = dates
    known = q[mid][0] & q[end][0]
    flood = q[mid][1] & ~q[end][1]
    masks = {
        "model_inside": model & member,
        "model_outside": model & ~member,
        "district_only": member & ~model,
    }
    for key, area in masks.items():
        record = dict(
            total=int(area.sum()), on_survey=int((area & valid).sum()), tests={}
        )
        for test, pre in [
            ("september", [dates[0]]),
            ("november", [dates[1]]),
            ("both", dates[:2]),
        ]:
            eligible = area & known & np.logical_and.reduce([q[d][0] for d in pre])
            intermittent = (
                eligible & flood & np.logical_and.reduce([~q[d][1] for d in pre])
            )
            support = eligible & sample(on_terrain)
            row = dict(
                clear=int(eligible.sum()),
                transient=int(intermittent.sum()),
                testable=int(support.sum()),
                transient_testable=int((intermittent & support).sum()),
                scenarios={},
            )
            for tag, p in scenarios.items():
                row["scenarios"][tag] = dict(
                    covered=int((p & intermittent & support).sum()),
                    false_water=int((p & ~intermittent & support).sum()),
                    missed=int((~p & intermittent & support).sum()),
                )
            record["tests"][test] = row
        out["regions"][key] = record
    assert out["regions"]["model_inside"]["total"] + out["regions"]["model_outside"][
        "total"
    ] == int(model.sum())
    assert (
        abs(int(model.sum()) * 900 - len(IDS) * block.dx**2)
        < 0.004 * len(IDS) * block.dx**2
    )
    assert sum(int((area & member).sum()) for area in masks.values()) == int(
        member.sum()
    )
    return out


if __name__ == "__main__":
    data = run()
    print(
        data["area_m2"],
        data["cell_inside_count"],
        data["sites"],
        data["breach_inside"],
        data["breach_to_boundary_m"],
        data["stage_m"],
    )
    for k, v in data["regions"].items():
        print(k, v["total"], v["tests"]["both"])
    report(data, HERE / "district.json")
