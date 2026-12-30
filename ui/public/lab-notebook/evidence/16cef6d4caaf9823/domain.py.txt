"""Hydrographic identity check. Keep the original window as a control."""

from collections import Counter
import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt, label
import shapely
from shapely.geometry import Point, box, shape
from archives import BASE, TEST, emit, digest, read, source
from series import training, recent
from geometry216 import features, masks, grid, SHAPE
from ncat216 import CACHE, location
from flood import controls
from banks216 import majority, score
from pool import products
from spatial import survey


def classify():
    refs, items = features()
    _, m = masks()
    lon, lat = location()
    assert (
        f"lat={lat:.8f}&lon={lon:.8f}"
        in source("reference.json")["forward"]["usgs"]["url"]
    )
    x, y = Transformer.from_crs(4326, 32610, always_xy=True).transform(lon, lat)
    station = Point(x, y)
    bounds = box(*(grid * (0, SHAPE[0])), *(grid * (SHAPE[1], 0)))
    assert bounds.contains(station)
    col, row = ~grid * (x, y)
    parts, total = label(~m["barrier"])
    chosen = int(parts[int(row), int(col)])
    records = []
    repairs = []
    masks_by_name = {}

    def geometries(key):
        for entry in items[key]:
            p = {k.lower(): v for k, v in entry["properties"].items()}
            g = shape(transform_geom(4326, 32610, entry["geometry"]))
            if not g.is_valid:
                assert key == "area" and g.geom_type in ("Polygon", "MultiPolygon")
                candidate = shapely.make_valid(g)
                assert candidate.is_valid and candidate.geom_type in (
                    "Polygon",
                    "MultiPolygon",
                )

                def crosses(ring):
                    p = np.asarray(ring.coords)
                    a, b = p[:-1], p[1:]
                    use = (a[:, 1] > y) != (b[:, 1] > y)
                    a, b = a[use], b[use]
                    left = x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / (
                        b[:, 1] - a[:, 1]
                    )
                    return bool(left.sum() % 2)

                parts0 = (g,) if g.geom_type == "Polygon" else g.geoms
                inside = any(
                    crosses(poly.exterior)
                    and not any(crosses(ring) for ring in poly.interiors)
                    for poly in parts0
                )

                def mask(z):
                    return rasterize(
                        [(z, 1)],
                        out_shape=SHAPE,
                        transform=grid,
                        all_touched=True,
                        dtype="uint8",
                    )

                delta = int((mask(g) != mask(candidate)).sum())
                assert not delta and inside == candidate.contains(station)
                assert bool(mask(g)[int(row), int(col)]) == inside
                repairs.append(
                    dict(
                        name=p["permanent_identifier"],
                        defect=shapely.is_valid_reason(g),
                        total_area_change=candidate.area - g.area,
                        changes=delta,
                        inside=inside,
                        repaired=candidate.geom_type,
                    )
                )
                g = candidate
            clip = g.intersection(bounds)
            if not clip.is_empty:
                yield p, g, clip

    for p, g, area in geometries("area"):
        name = p["permanent_identifier"]
        raster = rasterize(
            [(g, 1)], out_shape=SHAPE, transform=grid, all_touched=True, dtype="uint8"
        ).astype(bool)
        matches = []
        names = set()
        for f, _, clip in geometries("flow"):
            if not f["gnis_name"]:
                continue
            inside = clip.intersection(area).length
            exact = f["wbarea_permanent_identifier"] == name
            if not exact and inside <= 0:
                continue
            assert exact
            names.add(f["gnis_name"])
            matches.append(
                dict(
                    label=f["gnis_name"],
                    key=f["permanent_identifier"],
                    exact=exact,
                    interior_m=inside,
                    distance_m=clip.distance(station),
                )
            )
        description = (
            next(iter(names))
            if len(names) == 1
            else ("ambiguous" if names else "unnamed")
        )
        masks_by_name[description] = masks_by_name.get(description, False) | raster
        records.append(
            dict(
                polygon=name,
                class_id=p["ftype"],
                label=description,
                links=matches,
                distance=area.distance(station),
                area_in_grid=area.area,
                gauge_interior=area.contains(station),
                contact_counts=sorted(Counter(int(v) for v in parts[raster]).items()),
            )
        )
    assert np.array_equal(np.logical_or.reduce(list(masks_by_name.values())), m["area"])
    named = masks_by_name["Tule Canal"]
    other = np.logical_or.reduce(
        [
            mask
            for name, mask in masks_by_name.items()
            if name not in ("Tule Canal", "ambiguous", "unnamed")
        ]
    )
    apart = majority(other) & ~majority(named)
    bands = 10.0 * distance_transform_edt(~m["tule"])[1::3, 1::3]
    domains = dict(
        all=np.ones_like(apart), other=apart, tule=majority(named), near=bands <= 300.0
    )
    if chosen:
        domains["inside"] = majority(parts == chosen)
        domains["outside"] = ~domains["inside"]
        domains["gauge"] = domains["inside"] & ~apart
        domains["elsewhere"] = ~domains["gauge"]
    return dict(
        channel=refs["flow"],
        mask=refs["area"],
        station_file=digest(CACHE / "site.json"),
        c=int(col),
        r=int(row),
        repairs=repairs,
        polygons=records,
        components=total,
        selected=chosen,
        grid_counts={k: int(v.sum()) for k, v in domains.items()},
        shapely=shapely.__version__,
        geos=shapely.geos_version_string,
    ), domains


def evaluate(data, domains, occurrence):
    terrain = survey()
    out = {}
    for mode in ("all", "low", "moderate", "high"):
        actual = {
            d: r
            for d, r in data.items()
            if mode == "all"
            or (mode == "low" and r["discharge"] < 50.0)
            or (mode == "moderate" and 50 <= r["discharge"] <= 500.0)
            or (mode == "high" and r["discharge"] > 100.0)
        }
        if not actual:
            continue
        rows = out[mode] = dict(n=len(actual), domains={})
        for area, mask in domains.items():
            group = rows["domains"][area] = {}
            for op in ("qa", "spectral"):
                counters = {}
                for day, r in actual.items():
                    if op not in r:
                        continue
                    good, wet = r[op]
                    candidates = dict(
                        static=terrain["static"],
                        original=majority(terrain["z"] < r["stage"]),
                    )
                    if mode == "low":
                        k = "days_majority_any"
                        candidates["earlier"] = occurrence.get(
                            day[:4], occurrence["all"]
                        )[k]
                    for arm, p in candidates.items():
                        counters.setdefault(arm, []).append(
                            score(good & mask, wet, p)[:5]
                        )
                if counters:
                    group[op] = {
                        key: np.asarray(vals).sum(axis=0).tolist()
                        for key, vals in counters.items()
                    }
        if "gauge" in domains:
            for op, arms in rows["domains"]["all"].items():
                for key, counts in arms.items():
                    assert np.array_equal(
                        counts,
                        np.add(
                            *[
                                rows["domains"][k][op][key]
                                for k in ("gauge", "elsewhere")
                            ]
                        ),
                    )
    return out


def run():
    geog, sub = classify()
    archive = training()
    occurrence = {"all": products(archive)[0]}
    for year in set(k[:4] for k in archive):
        occurrence[year] = products(
            {d: r for d, r in archive.items() if d[:4] != year}
        )[0]
    out = dict(
        geography=geog,
        source=digest(BASE / "pool.json"),
        columns=["valid", "wet", "false_wet", "false_dry", "wrong"],
    )
    for name, data in [
        ("development", archive),
        ("later", recent(TEST, "standard")),
        ("stress", controls()),
    ]:
        out[name] = evaluate(data, sub, occurrence)
    assert (
        out["later"]["all"]["domains"]["all"]["qa"]["original"]
        == read(BASE / "verification.json")["clocks"]["standard"]["results"]["0.0"][
            "groups"
        ]["all"]["qa"]["original"]
    )
    return out


if __name__ == "__main__":
    report = run()
    print(report["geography"])
    for cohort in ("development", "later", "stress"):
        print(cohort)
        for key, group in report[cohort]["low"]["domains"].items():
            print(
                key,
                group["qa"]["original"][:2],
                {k: v[4] for k, v in group["qa"].items()},
            )
    emit(report, "domain")
