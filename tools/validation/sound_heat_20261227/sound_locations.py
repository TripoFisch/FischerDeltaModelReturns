"""Trace tide checks to the model's computational points and NOAA gauge locations."""
import argparse
from hashlib import sha256
from pathlib import Path
import tomllib

from sound_source import HERE, OUTER, INSIDE, TIDAL, checked, read, save

ROOT = TIDAL.parent


def layers():
    from pyproj import Transformer
    from shapely import transform, union_all
    from shapely.geometry import LineString, shape

    datum = Transformer.from_crs(4326, 32610, always_xy=True)

    def project(obj):
        return transform(obj, datum.transform, interleaved=False)

    network = read(ROOT / "tidal.json")
    segments = {c["id"]: project(LineString(c["coords"])) for c in network["channels"]}
    mapped = read(ROOT / "display_water.json")
    polygons = [shape(f["geometry"]) for f in mapped["geojson"]["features"]]
    valid = [p for p in polygons if p.is_valid]
    return network, segments, project(union_all(valid)), project, len(polygons)-len(valid)


def crossing(a, b, water):
    from shapely.geometry import LineString

    line = LineString([a, b])
    return dict(length_m=round(line.length, 1), outside_m=round(line.difference(water).length, 1))


def match(channels, station):
    from fdmr_plugins.open_network import place, place_along

    try:
        c, k = place(channels, station)
        j, distance = place_along(channels, station)
    except ValueError as e:
        if "in no channel" not in str(e):
            raise
        return None
    assert c == j
    return dict(channel=channels[c]["id"], section=k, along_m=round(distance, 1))


def trace(folder):
    from shapely.geometry import Point

    refs = checked(folder, "fetch.jsonl")
    inventory = read(HERE/"inventory.json")
    net, lines, water, project, invalid = layers()
    cfg = tomllib.loads(TIDAL.read_text("utf8"))
    manifest = tomllib.loads((ROOT/"region.toml").read_text("utf8"))
    listed = {s["site"] for s in manifest["stations"] if s["source"] == "noaa-tides"}
    sample = {s["site"]: s for s in cfg["stations"]}
    force = {s["stage"]["site"]: s for s in cfg["junctions"] if "stage" in s}
    assert set(force) == set(OUTER) and set(sample) == set(INSIDE)
    result = {}
    for site in OUTER+INSIDE:
        name = f"{site}-details.json"
        meta = read(folder/name)
        assert meta["id"] == site and refs[name]["url"] == meta["self"]
        g = inventory["gauges"][site]
        p = project(Point(g["lon"], g["lat"]))
        closest = min(lines, key=lambda k: p.distance(lines[k]))
        line = lines[closest]
        foot = line.interpolate(line.project(p))
        d = dict(name=g["name"], coordinate=[g["lon"], g["lat"]], established=meta["established"],
                 removed=meta["removed"], fetched=site in listed, outlook=site in cfg["gauge_forecast"]["sites"],
                 nearest=closest, on_map=bool(water.covers(p)), to_nearest=crossing(p, foot, water))
        if site in sample:
            old = sample[site]
            s = project(Point(old["lon"], old["lat"]))
            new = dict(old, lon=g["lon"], lat=g["lat"])
            d.update(role="comparison", to_config=crossing(p, s, water), off_m=old["off_m"],
                     used=match(net["channels"], old), at_gauge=match(net["channels"], new))
        else:
            node = force[site]["id"]
            s = project(Point(net["junctions"][node]))
            d.update(role="stage", node=node, to_config=crossing(p, s, water))
        result[site] = d
    paths = ("tidal.json", "tidal.toml", "region.toml", "display_water.json")
    return dict(sites=result, excluded=invalid, receipts=refs, coverage_bbox=read(ROOT/"display_water.json")["coverage_bbox"],
                region_sha256={k: sha256((ROOT/k).read_bytes()).hexdigest() for k in paths})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    result = trace(p.parse_args().folder)
    save(HERE/"locations.json", result)
    print("invalid", result["excluded"])
    for k, s in result["sites"].items():
        print(k, s["nearest"], s["to_nearest"], s["to_config"], s.get("used"), s.get("at_gauge"))
