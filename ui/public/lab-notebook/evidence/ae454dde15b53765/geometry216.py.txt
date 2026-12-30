"""Independent terrain and mapped sources for a geographic transfer of bank storage."""

import sys
from pathlib import Path

import numpy as np
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.warp import transform_geom
from pyproj import Transformer
from scipy.ndimage import binary_dilation, label

from sources216 import HERE, read, digest, report
from structures216 import requests
from images216 import FRAME
from ncat216 import location
from storage216 import saddle, Storage, checks

ROOT = Path(sys.argv[2])
SURVEY = HERE.parent / "delta_flood_drainage_20261230" / "survey.json"
NHD = HERE.parent / "delta_flood_boundary_20261230" / "sources.json"
PRIOR = HERE.parent / "hope216_geometry_20261230"
proof = read(PRIOR / "checks.json")
assert digest(PRIOR / "storage216.py") == proof["scripts"]["storage216.py"]
base = Affine(*FRAME["affine"][:6]) * Affine.translation(40, 57)
grid = base * Affine.scale(1 / 3, 1 / 3)
SHAPE = (198, 300)


def relief():
    prior = read(SURVEY)
    p = ROOT / "flooddrainage" / "bare.npz"
    assert digest(p) == prior["sha256"]["bare.npz"]
    with np.load(p, allow_pickle=False) as f:
        assert int(f["epsg"]) == 26910
        z = f["z"].astype(float)
        t = Affine(*f["affine"][:6])
    assert t.a == 1 and t.e == -1
    x, y = Transformer.from_crs(32610, 26910, always_xy=True).transform(*grid * (0, 0))
    col, row = ~t * (x, y)
    a, b = round(col), round(row)
    assert max(abs(col - a), abs(row - b)) <= 0.5 and a >= 0 and b >= 0
    data = z[b : b + 1980, a : a + 3000]
    assert data.shape == (1980, 3000) and np.all(np.isfinite(data))
    grouped = data.reshape(198, 10, 300, 10)
    return dict(
        median=np.median(grouped, axis=(1, 3)),
        minimum=grouped.min(axis=(1, 3)),
        centre=grouped[:, 4:6, :, 4:6].mean(axis=(1, 3)),
        mean=grouped.mean(axis=(1, 3)),
    )


def features():
    data = {}
    sources = {}
    for name, url, p in requests():
        entry = read(p)
        assert not entry.get("properties", {}).get("exceededTransferLimit")
        data[name] = entry["features"]
        sources[name] = dict(sha256=digest(p), url=url, n=len(data[name]))
    prior = read(NHD)
    for name in ("area", "flow", "wetlands"):
        p = ROOT / "floodboundary" / (name + ".json")
        record = prior["map"][name]
        assert digest(p) == record["sha256"]
        data[name] = read(p)["features"]
        sources[name] = dict(sha256=digest(p), url=record["url"], n=len(data[name]))
    return sources, data


def masks():
    sources, data = features()

    def paint(name, choose=lambda p: True):
        geoms = [
            (transform_geom(4326, 32610, x["geometry"]), 1)
            for x in data[name]
            if choose({k.lower(): v for k, v in x["properties"].items()})
        ]
        if not geoms:
            return np.zeros(SHAPE, bool)
        return rasterize(
            geoms, out_shape=SHAPE, transform=grid, all_touched=True, dtype="uint8"
        ).astype(bool)

    masks = {k: paint(k) for k in ("area", "levee", "embankment", "crown", "bridge")}
    masks["tule"] = paint("flow", lambda p: p["gnis_name"] == "Tule Canal")
    masks["other"] = paint("flow", lambda p: p["ftype"] in (336, 460))
    masks["marsh"] = paint(
        "wetlands", lambda p: p["wetland_type"] not in ("Riverine", "Freshwater Pond")
    )
    masks["surface"] = paint(
        "wetlands", lambda p: p["wetland_type"] in ("Riverine", "Freshwater Pond")
    )
    masks["barrier"] = masks["levee"] | masks["embankment"]
    masks["wide"] = binary_dilation(masks["barrier"], np.ones((3, 3), bool))
    masks["broad"] = masks["area"] | masks["other"] | masks["tule"]
    return sources, masks


def geometry(z, m, source="tule", block="barrier"):
    stop = m[block] if block else np.zeros(SHAPE, bool)
    core = m[source] & ~stop
    extra = ~core & ~stop
    assert np.count_nonzero(core) > 0 and z.shape == SHAPE
    edge = saddle(z, core, extra, stop)
    assert not np.isfinite(edge[stop | core]).any()
    surface = np.where(core, z, edge)
    assert np.all(surface >= z)
    return surface, core, edge


def characterize(z, m, origin):
    h, core, s = geometry(z, m, origin)
    _, n = label(core)
    top = ~np.isinf(s)
    curve = Storage(z[core], s[top], 100.0)
    controls = {}
    for height in (2.5, 3.0, 3.89, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0):
        wet = h < height
        labeled, count = label((z < height) & ~m["barrier"])
        connected = np.zeros(count + 1, bool)
        connected[labeled[core]] = True
        connected[0] = False
        assert np.array_equal(connected[labeled], wet)
        main, extra = curve.volumes(height)
        assert abs(main + extra - np.maximum(height - h, 0).sum() * 100.0) < 1e-5
        if main + extra:
            assert abs(curve.level(main + extra) - height) < 1e-8
        controls[height] = dict(
            visible_m2=int(wet.sum() * 100), source_m3=main, connected_m3=extra
        )
    return dict(
        core_parts=n,
        source_pixels=int(core.sum()),
        finite_pixels=int(top.sum()),
        unreachable=int((~m["barrier"] & ~core & ~top).sum()),
        levels=controls,
    )


def run():
    sources, m = masks()
    terrain = relief()
    x, y = Transformer.from_crs(4326, 32610, always_xy=True).transform(*location())
    i, j = np.indices(SHAPE)
    u, v = grid * (j + 0.5, i + 0.5)
    dist = np.hypot(u - x, v - y)
    summary = {}
    for name, mask in m.items():
        lab, n = label(mask, np.ones((3, 3), bool))
        summary[name] = dict(
            pixels=int(mask.sum()),
            parts=n,
            nearest_centre_m=float(np.min(dist[mask])) if mask.any() else None,
            connected_north_south=bool((set(lab[0, :]) & set(lab[-1, :])) - {0}),
        )
    assert (
        summary["tule"]["connected_north_south"]
        or summary["broad"]["connected_north_south"]
    )
    out = dict(
        sources=sources,
        geometry=summary,
        provenance=dict(
            storage=digest(PRIOR / "storage216.py"),
            terrain=digest(SURVEY),
            hydrography=digest(NHD),
        ),
        profiles={},
        checks=checks(),
    )
    for key, bed in terrain.items():
        out["profiles"][key] = dict(
            plateau=int((np.rint(bed * 100) == 389).sum()),
            percentiles=np.percentile(bed, [0, 10, 50, 90, 100]).tolist(),
            origins={
                name: characterize(bed, m, name) for name in ("tule", "area", "broad")
            },
        )
    return out


if __name__ == "__main__":
    assert __debug__
    result = run()
    print(
        [
            (k, v["pixels"], v["connected_north_south"])
            for k, v in result["geometry"].items()
        ]
    )
    for k, v in result["profiles"]["median"]["origins"].items():
        print(
            k, v["unreachable"], [r["visible_m2"] / 1.0e6 for r in v["levels"].values()]
        )
    report(result, "geometry")
