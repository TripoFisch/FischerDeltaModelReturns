"""Geometry alone can flag a candidate water path. Never infer an operated gate."""

import numpy as np
from scipy.ndimage import label
import shapely
from shapely.geometry import LineString, shape, box
from rasterio.warp import transform_geom
from field_sources import HERE, sha, prior, emit
from mappedflows import sites
from fixedline import TARGET, line
from pixels import POSE
from retention import context
from edge_metrics import runs
from geometry216 import features
from local216 import read_layer
from tiger216 import features as road
from sources216 import BOX


def collect():
    original, features0 = features()
    receipts = {}
    groups = {}

    def add(tag, geo):
        if not geo.is_valid or geo.is_empty:
            raise ValueError("Invalid geometry")
        groups.setdefault(tag, []).append(geo)

    for layer in ("flow", "levee", "bridge", "embankment"):
        receipts[layer] = original[layer]
        for feature in features0[layer]:
            geo = shape(transform_geom(4326, 32610, feature["geometry"]))
            if layer != "flow":
                add(layer, geo)
                continue
            p = feature["properties"]
            name = p["gnis_name"]
            tag = (
                "tule"
                if name == "Tule Canal"
                else "named-drain"
                if name == "West Drainage Canal"
                else "ditches"
                if p["ftype"] == 336
                else "other-lines"
            )
            add(tag, geo)
            if tag in ("tule", "named-drain", "ditches"):
                direction = "coded" if p["flowdir"] == 1 else "unknown"
                add(tag + "-" + direction, geo)
    for key, rows, proof in sites():
        receipts["county-" + key] = proof
        groups["county-" + key] = []
        for f in rows:
            add("county-" + key, shape(transform_geom(4326, 32610, f["geometry"])))
    for k in (2, 6, 8, 9):
        data, src = (read_layer if k > 6 else road)(k)
        tag = "rail" if k == 9 else "roads-" + str(k)
        receipts[tag] = src
        for feature in data:
            for v in feature["geometry"]["paths"]:
                add(tag, LineString(v))
    return groups, receipts


def geom(edge, displacement):
    x, y = POSE * edge.points(displacement / 10.0)
    return LineString(np.stack([x, y], axis=1))


def edges():
    patches = prior("footprint")["dates"][TARGET]["groups"]["missed"]["four"]["hectare"]
    for day, row, now, zones in context():
        if day != TARGET:
            continue
        clear, wet = row["labels"]["green_nir"]
        reach = clear & zones["reach"]
        wet_group = wet & reach & ~now
        dry = reach & ~wet
        ids, count = label(wet_group)
        n = np.bincount(ids.ravel(), minlength=count + 1)
        for target in patches:
            (k,) = np.flatnonzero(n == target["samples"])
            lines = runs(ids == k, dry)
            length = target["straight_m"] / 10
            assert lines[0].length == length
            for e in lines:
                if e.length == length:
                    yield target["samples"], e
        break


def evidence(edge, groups):
    extent = shape(
        transform_geom(4326, 32610, box(*map(float, BOX.split(","))).__geo_interface__)
    )
    anchor = geom(edge, 0)
    assert extent.contains(anchor)
    alternatives = [geom(edge, d) for d in range(-500, 501, 10) if abs(d) >= 40]
    clipped = [g for g in alternatives if extent.contains(g)]

    def report(items):
        summary = dict(records=len(items))
        if not items:
            return summary
        distance = shapely.distance(anchor, items)
        closest = items[int(np.argmin(distance))]
        minimum = float(distance.min())
        union = shapely.union_all(items)
        matches = shapely.distance(clipped, union) if clipped else np.empty(0)
        summary.update(
            min_m=minimum,
            intersects=int((distance == 0).sum()),
            within10=int((distance <= 10.0).sum()),
            nearer_fraction=float((matches < minimum).mean()) if clipped else None,
        )
        lines = [
            seg for seg in shapely.get_parts(closest) if seg.geom_type == "LineString"
        ]
        if lines:
            track = min(lines, key=anchor.distance)
            near = shapely.shortest_line(track, anchor)
            pos = track.project(shapely.get_point(near, 0))
            a = track.interpolate(max(0.0, pos - 10.0))
            b = track.interpolate(min(track.length, pos + 10.0))
            angle = abs(np.degrees(np.arctan2(b.y - a.y, b.x - a.x)))
            if edge.vertical:
                angle = abs(90 - angle)
            summary.update(
                angle_deg=float(min(angle, 180 - angle)),
                nearest_end_m=float(
                    min(anchor.distance(shapely.get_point(track, i)) for i in (0, -1))
                ),
            )
        return summary

    result = {tag: report(v) for tag, v in groups.items()}
    structures = (
        groups["county-gate"]
        + groups["county-weir"]
        + groups["county-pump"]
        + groups.get("bridge", [])
    )
    water = (
        groups["tule"]
        + groups["named-drain"]
        + groups["ditches"]
        + groups["county-waterway"]
    )
    route = shapely.union_all(water).intersection(anchor)
    overlap = (
        not route.is_empty
        and len(structures) > 0
        and min(route.distance(t) for t in structures) <= 10.0
    )
    return dict(
        alternatives=len(clipped), crossing_supported=bool(overlap), layers=result
    )


def run():
    groups, records = collect()
    results = {}
    primary = None
    for size, e in edges():
        key = f"{size}_{e.line}_{e.start}_{e.wet_sign}_{int(e.vertical)}"
        results[key] = dict(length_m=e.length * 10, **evidence(e, groups))
        if e == line():
            primary = key
    assert primary and len(results) >= 8
    return dict(
        source=records, primary=primary, frame=sha(HERE / "frame.json"), lines=results
    )


if __name__ == "__main__":
    out = run()
    k = out["lines"][out["primary"]]
    for tag, r in k["layers"].items():
        print(
            tag,
            r["records"],
            round(r.get("min_m", -1), 2),
            r.get("within10"),
            r.get("angle_deg"),
        )
    print(
        "controls",
        k["alternatives"],
        "candidate",
        k["crossing_supported"],
        "patches",
        len(out["lines"]),
        sum(o["crossing_supported"] for o in out["lines"].values()),
    )
    print("gate", out["source"]["county-gate"]["label"])
    emit(out, "controls")
