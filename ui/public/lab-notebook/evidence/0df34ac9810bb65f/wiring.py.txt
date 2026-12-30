"""Identify the channel, station and handoffs without changing release boundaries."""

import tomllib
import re
from collections import Counter
from rasterio.warp import transform_geom
from shapely.geometry import Point, LineString, box, shape, mapping
from shapely.ops import unary_union
from inputs import HERE, OLD, emit, read, digest
from geometry216 import features, grid, SHAPE
from ncat216 import location

REGION = HERE.parents[2] / "regions" / "sf-bay-delta"


def project(geom):
    return shape(transform_geom(4326, 32610, mapping(geom)))


def context():
    refs, data = features()
    region = tomllib.loads((REGION / "region.toml").read_text())
    block = tomllib.loads((REGION / "blocks/yolo.toml").read_text())["block"]
    topology = read(REGION / "yolo.json")
    assert block["id"] == topology["reach"] == "yolo" and block["dims"] == 1
    (gauge,) = [r for r in region["gauges"] if r.get("reach") == "yolo"]
    assert gauge["site"] == "11453000" and gauge["role"] == "release"
    ports = {
        v["id"]: {k: v[k] for k in ("role", "joins", "quantities")}
        for v in block["port"]
    }
    assert ports["mouth"]["joins"] == "delta:node:710"
    assert ports["release"]["quantities"] == ["discharge"] and ports["cache"][
        "quantities"
    ] == ["parcels"]
    stations = {
        k: project(Point(*pt))
        for k, pt in dict(
            federal=location(),
            registered=[gauge["lon"], gauge["lat"]],
            release=topology["coords"][0],
        ).items()
    }
    handoffs = {
        v["from"]: v["to"] for v in region["handoffs"] if "yolo" in (v["from"], v["to"])
    }
    (cache,) = [r for r in region["reaches"] if r["id"] == "cache"]
    assert topology["coords"][0] == cache["mouth"]
    model = project(LineString(topology["coords"]))
    known = read(OLD / "domain.json")["geography"]
    for k, r in [("flow", "channel"), ("area", "mask")]:
        assert refs[k]["sha256"] == known[r]["sha256"]
    records = [r for r in known["polygons"] if r["label"] == "Tule Canal"]
    assert len(records) == 1
    fid = records[0]["polygon"]
    shape_attrs = Counter()
    hydrokeys = {}
    extent = box(*(grid * (0, SHAPE[0])), *(grid * (SHAPE[1], 0)))
    matches = {}
    for layer, items in data.items():
        for entry in items:
            properties = {k.lower(): v for k, v in entry["properties"].items()}
            geometry = shape(transform_geom(4326, 32610, entry["geometry"]))
            if not geometry.intersects(extent):
                continue
            shape_attrs[layer] += 1
            if layer == "station" and properties.get("name") == "YBY":
                assert geometry.geom_type == "Point"
                stations["county"] = geometry
            if re.search(
                r"\b(gate|weir|culvert|sluice|pump|spillway)\b", str(properties), re.I
            ):
                matches[layer] = matches.get(layer, 0) + 1
            if layer == "flow" and properties["gnis_name"] == "Tule Canal":
                assert properties["wbarea_permanent_identifier"] == fid
                hydrokeys[properties["permanent_identifier"]] = geometry.intersection(
                    extent
                )
    assert set(hydrokeys) == {v["key"] for v in records[0]["links"]}
    lines = unary_union(list(hydrokeys.values()))
    return dict(
        stations=stations,
        model=model,
        reach=lines,
        bounds=extent,
        report=dict(
            shape_source=digest(REGION / "yolo.json"),
            reference=known["station_file"],
            ports=ports,
            law=block["laws"],
            handoffs=handoffs,
            counts=shape_attrs,
            control_terms=matches,
            cache_bridge=cache["mouth_bridge_m"],
            source={k: v["sha256"] for k, v in refs.items()},
            graph=sorted(hydrokeys),
            polygon=fid,
        ),
    )


def run():
    info = context()
    official = info["stations"]["federal"]
    model = info["model"]
    area = info["bounds"]
    line = info["reach"]
    report = info["report"]
    comparisons = {}
    for name, point in info["stations"].items():
        near = line.interpolate(line.project(point))
        comparisons[name] = dict(
            gauge_distance=point.distance(official),
            dist_to_canal=line.distance(point),
            dist_to_model=model.distance(point),
            station_m=model.project(point),
            right_m=point.x - near.x,
            north_m=point.y - near.y,
        )
    overlap = model.intersection(area)
    distances = [
        line.distance(overlap.interpolate(i, normalized=True))
        for i in [k / 100.0 for k in range(101)]
    ]
    report.update(
        points=comparisons,
        official_line_m=line.length,
        modeled_line_m=overlap.length,
        maximum_mismatch_m=max(distances),
        handoff_length_m=model.length,
    )
    return report


if __name__ == "__main__":
    z = run()
    print(z["points"], z["counts"], z["control_terms"])
    print(
        z["official_line_m"],
        z["modeled_line_m"],
        z["maximum_mismatch_m"],
        z["handoffs"],
    )
    emit(z, "wiring")
