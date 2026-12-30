"""Screen public control lines and preserve spatial uncertainty."""

from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import binary_dilation
import shapely
from rasterio.features import rasterize
from rasterio.transform import Affine

from controlsites import layers, url
from storage216 import Storage, saddle, checks
from margin import survey_lookup, BOX_ALL, test_metrics, connect
from district import grid, landsat, clip
from compare import (
    ROOT,
    HERE,
    IDS,
    z,
    x,
    y,
    inside,
    pixel_area,
    report,
    back,
    tr,
    POS,
    sha,
)
from fields import geometry, inputs, read
from frame import level
from terrain import water


def project(g):
    return shapely.transform(g, tr.transform, interleaved=False)


def geometry_lines(poly):
    channels = Path(sys.argv[2]).parent / "partition" / "new-hope-lines.geojson"
    features = read(channels)["features"]
    ditches = shapely.union_all(
        [
            shapely.geometry.shape(r["geometry"])
            for r in features
            if r["properties"]["ftype"] == 336
        ]
    )
    boundary = project(poly)
    work = project(ditches).intersection(boundary)
    assert not work.is_empty
    fail = project(shapely.Point(*POS))
    layers_m = {}
    masks = {}
    report = {
        "canal_sha256": sha(channels),
        "in_district_canal_m": work.length,
        "layers": {},
    }
    for name in layers:
        path = ROOT / (name + ".geojson")
        data = read(path)
        assert not data.get("properties", {}).get("exceededTransferLimit")
        props = [r["geometry"] for r in data["features"]]
        group = shapely.union_all([shapely.geometry.shape(m) for m in props])
        line = project(group)
        layers_m[name] = line
        section = line.intersection(boundary)
        crossings = section.intersection(work)
        count = lambda g: len(shapely.get_parts(g))
        report["layers"][name] = dict(
            source=url(name),
            sha256=sha(path),
            source_features=len(props),
            inside_count=count(section),
            inside_length_m=section.length,
            nhd_intersection_pieces=count(crossings),
            nearest_failure_m=fail.distance(line) if len(props) else None,
        )
        if name in ("levee", "rail", "road", "embankment"):
            assert props
            masks[name] = rasterize(
                ((m, 1) for m in props),
                out_shape=z.shape,
                fill=0,
                transform=Affine(0.0001, 0, -121.51, 0, -0.0001, 38.27),
                all_touched=True,
            ).astype(bool)
    all_lines = np.logical_or.reduce(list(masks.values()))
    fixed = masks["levee"] | masks["embankment"]
    drain = shapely.get_parts(layers_m["drain"].intersection(boundary))
    report["checked_drains"] = len(drain)
    report["drains_near_canal_30m"] = int(np.sum(shapely.distance(drain, work) <= 30))
    return dict(
        hard=fixed,
        mapped=all_lines,
        wide=binary_dilation(all_lines, np.ones((3, 3), bool)),
    ), report


def run():
    out = dict(checks=checks())
    previous = read(HERE / "district.json")
    assert sha(ROOT / "county.geojson") == previous["source_sha256"]
    geo = read(ROOT / "county.geojson")["features"][0]["geometry"]
    district = shapely.geometry.shape(geo)
    masks, out["lines"] = geometry_lines(district)
    poly = project(district)
    u, v = np.meshgrid(
        np.arange(BOX_ALL[0] + 15, BOX_ALL[2], 30),
        np.arange(BOX_ALL[3] - 15, BOX_ALL[1], -30),
    )
    lon, lat = back.transform(u, v)
    model = np.isin(grid(lon, lat), IDS)
    member = clip(poly, u, v)
    a, b, good = survey_lookup(lon, lat)

    def sample(field):
        return good & field[a, b]

    terrain = clip(district, x, y) & ~water
    extra = terrain & ~np.isin(grid(x, y), IDS)
    assert not np.any(inside & extra)
    outer = member & ~model & sample(terrain)
    core = member & model & sample(inside)
    far = outer & ~binary_dilation(model, np.ones((3, 3), bool))
    groups = dict(core=core, fringe=outer, far=far, total=core | outer)
    profiles = dict(
        base=np.full(z.shape, np.inf), unrestricted=np.where(extra, z, np.inf)
    )
    masks = dict(connected=np.zeros_like(inside), **masks)
    for name, mask in masks.items():
        profiles[name] = saddle(z, inside, extra, mask)
    for left, right in zip(
        ("unrestricted", "connected", "hard", "mapped"),
        ("connected", "hard", "mapped", "wide"),
    ):
        assert np.all(profiles[left] <= profiles[right])
    curves = {
        k: Storage(z[inside], p[np.isfinite(p)], pixel_area)
        for k, p in profiles.items()
    }
    out["area_m2"] = dict(
        core=float(pixel_area * inside.sum()),
        permitted=float(pixel_area * extra.sum()),
        added={
            k: float(pixel_area * np.isfinite(p).sum()) for k, p in profiles.items()
        },
    )
    data, labels, _ = inputs()
    beds = geometry()[1][0]
    earlier = read(HERE.parent / "new_hope_events_20261230/baseline.json")
    rows = {obj["acquisition"][:10]: obj for obj in earlier["earlier"]}
    rows.update(data["photos"])
    dry = np.ones_like(core)
    for day in ("1985-09-26", "1985-11-06"):
        ok, w = landsat(day, rows[day], BOX_ALL)
        dry &= ok & ~w
    out["days"] = {}
    reference = read(HERE / "gap.json")
    assert outer.sum() == reference["starting_pixels"]["covered_ground"]
    for day, prior in reference["days"].items():
        h = level(beds, labels[day][0])
        assert abs(h - prior["level_m"]) < 1e-9
        ok, obs = landsat(day, rows[day], BOX_ALL)
        known = ok & dry
        target = curves["base"].volumes(h)[0]
        rec = dict(volume_m3=target, stage=h, methods={})
        for key, pr in profiles.items():
            curve = curves[key]
            # A zero budget must force no water even for an isolated deep pixel.
            stage = curve.level(target)
            main, added = curve.volumes(stage)
            gap = abs(main + added - target)
            assert gap < 1.0e-4 and (target == 0 or stage <= h + 1.0e-8)
            wet = (pr < stage) & (target > 0)
            test = (z < stage) & inside & (target > 0)
            if key in masks:
                reachable = (
                    connect((extra | inside) & ~masks[key] & (z < stage), inside)
                    & extra
                )
                assert not np.any(wet ^ reachable)
            pred = (model & sample(test)) | (~model & sample(wet))
            results = {}
            for g, m in groups.items():
                measured = m & known
                results[g] = test_metrics(obs, pred, measured)
                results[g]["scored"] = bool(measured.sum() * 2 >= m.sum())
            assert (
                results["total"]["error"]
                == results["core"]["error"] + results["fringe"]["error"]
            )
            assert target > 0 or not pred.any()
            if key == "base":
                assert (
                    prior["groups"]["covered"]["methods"]["no_extension"]["full"][
                        "error"
                    ]
                    == results["fringe"]["error"]
                )
            rec["methods"][key] = dict(
                stage=stage,
                stage_change_m=(stage - h if target > 0 else None),
                main_m3=main,
                added_m3=added,
                wet_added_m2=float(wet.sum() * pixel_area),
                omitted_pockets_m3=float((pr[wet] - z[wet]).sum() * pixel_area),
                residual_m3=gap,
                groups=results,
            )
        out["days"][day] = rec
    out["decision_gate"] = {}
    for name in curves:
        changes = []
        for r in out["days"].values():
            now = r["methods"][name]["groups"]["total"]
            assert now["scored"]
            changes.append(
                now["error"] - r["methods"]["base"]["groups"]["total"]["error"]
            )
        out["decision_gate"][name] = dict(
            error_change=changes, passes=(max(changes) <= 0 and sum(changes[2:4]) < 0)
        )
    return out


if __name__ == "__main__":
    assert __debug__
    result = run()
    print(result["decision_gate"], result["area_m2"])
    report(result, HERE / "conservative.json")
