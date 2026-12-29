"""Decode the seven checked NCEI fields and call Sturgeon's mesh routines."""

import json
import os
import re
import struct
import tomllib
from pathlib import Path

import numpy as np
import shapely
from fdmr_plugins.fvcom import mesh
from prism_mesh import PROJ, REGION, VALID, checksum, geodata
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points

from fetch_grid import FILE, NAMES, RAW, TARGET, WORK, catalog

DONOR = Path(os.environ["PRISM"])


def save(name, obj):
    Path(name + ".json").write_text(
        json.dumps(
            obj, indent=2, sort_keys=True, allow_nan=False, default=lambda x: x.item()
        )
        + "\n"
    )


def input_arrays():
    info = json.loads(FILE.read_bytes())
    assert catalog() == info["source"]
    assert sum(v["bytes"] for v in info["responses"].values()) <= info["limit"]
    for key, row in info["responses"].items():
        f = RAW / key
        assert f.stat().st_size == row["bytes"] and checksum(f) == row["sha256"]
    units = (RAW / "units").read_text()
    expected = {
        "lon": "degrees_east",
        "lat": "degrees_north",
        "x": "meters",
        "y": "meters",
        "h": "m",
    }
    for name, want in expected.items():
        block = units.split("\n    " + name + " {")[1].split("}")[0]
        assert 'String units "' + want + '";' in block
    assert 'String positive "down";' in units and "sea_floor_depth_below_geoid" in units
    head, raw = (RAW / "geometry").read_bytes().split(b"\nData:\n", 1)
    data = head.decode("ascii")
    assert data.strip().endswith("} " + TARGET + ";")
    data_lines = re.findall(r"^\s*(Float32|Int32) (\w+)(.*?);", data, re.MULTILINE)
    assert len(data_lines) == 7 and {p[1] for p in data_lines} == set(NAMES)
    vals = {}
    pointer = 0
    for kind, name, decl in data_lines:
        if name == "nv":
            assert decl == "[three = 3][nele = 102264]" and kind == "Int32"
            n = 3 * 102264
            dtype = ">i4"
        else:
            assert decl == "[node = 54120]" and kind == "Float32"
            n = 54120
            dtype = ">f4"
        assert struct.unpack_from(">II", raw, pointer) == (n, n)
        pointer += 8
        values = np.frombuffer(raw, dtype, n, pointer)
        assert np.isfinite(values).all()
        pointer += 4 * n
        vals[name] = values.astype(int if name == "nv" else float)
    assert pointer == len(raw)
    ids = vals["nv"].reshape(3, -1).T
    assert ids.min() == 1 and ids.max() == 54120
    lon = vals["lon"]
    return mesh.Fine(
        x=vals["x"],
        y=vals["y"],
        lon=np.where(lon > 180.0, lon - 360.0, lon),
        lat=vals["lat"],
        tri=ids - 1,
        depth=vals["h"],
        node_area=vals["art1"],
    )


def mesh_info(snapshot, indices):
    tri = snapshot.tri[indices]
    area = mesh.tri_area(snapshot.x, snapshot.y, tri)
    assert area.min() > 0.0
    unique, n = np.unique(mesh.edges_of(tri), axis=0, return_counts=True)
    assert n.max() <= 2
    count = len(snapshot.x)
    graph = coo_matrix(
        (np.ones(len(unique)), (unique[:, 0], unique[:, 1])), (count, count)
    ).tocsr()
    _, tag = connected_components(graph, directed=False)
    wet_parts = np.unique(tag[tri.ravel()])
    z = snapshot.depth
    volume = np.mean(np.maximum(0, z[tri]), axis=1) @ area
    x, y = snapshot.x[tri], snapshot.y[tri]
    sign = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (
        y[:, 1] - y[:, 0]
    )
    return {
        "nodes": len(np.unique(tri)),
        "elements": len(tri),
        "components": len(wet_parts),
        "area_m2": area.sum(),
        "minimum_area_m2": area.min(),
        "nominal_positive_volume_m3": volume,
        "clockwise": int((sign < 0).sum()),
        "unattached": count - len(np.unique(tri)),
        "perimeter_edges": int((n == 1).sum()),
        "dry_nodes": int((z[np.unique(tri)] <= 0).sum()),
        "bounds": [
            [float(min(x)), float(max(x))] for x in (snapshot.lon, snapshot.lat, z)
        ],
    }


def shore(snapshot, keep, wet):
    # Compare centroids in a common projected survey box.
    tri = snapshot.tri[keep]
    area = mesh.tri_area(snapshot.x, snapshot.y, tri)
    lat = snapshot.lat[tri].mean(axis=1)
    lon = snapshot.lon[tri].mean(axis=1)
    use = (lon > -123.12) & (lon < -121.83) & (lat > 37.35) & (lat < 38.28)
    x, y = PROJ.transform(lon[use], lat[use])
    mask = ~shapely.intersects_xy(wet, x, y)
    return {
        "shared_centers": int(use.sum()),
        "shared_area_m2": area[use].sum(),
        "dry_centers": int(mask.sum()),
        "dry_center_area_m2": area[use][mask].sum(),
        "largest_dry_triangle_m2": area[use][mask].max(initial=0.0),
    }


def supports(c, wet):
    stations = json.loads((DONOR / "geometry.json").read_bytes())["parts"]["stations"]
    points = np.column_stack(PROJ.transform(c.lon, c.lat))
    valid = (c.depth[c.tri] > 0.0).sum(axis=1) >= 2
    indices = np.flatnonzero(valid)
    triangles = shapely.polygons(points[c.tri[indices]])
    tree = shapely.STRtree(triangles)
    table = {}
    for code in VALID:
        obj = stations[code]
        p = Point(*PROJ.transform(obj["lon"], obj["lat"]))
        j = int(tree.nearest(p))
        element = int(indices[j])
        pos = points[c.tri[element]]
        test = triangles[j]
        _, nearest = nearest_points(p, test)
        pair = np.array(nearest.coords[0])
        distance = p.distance(test)
        on_land = (
            LineString([p, nearest]).difference(wet).length
            if distance > 1.0e-6
            else 0.0
        )
        basis = np.r_[pos.T, np.ones((1, 3))]
        w = np.linalg.solve(basis, np.r_[pair, 1.0])
        assert min(w) > -1.0e-7 and max(w) < 1.0000001
        w = np.maximum(0.0, w) * (c.depth[c.tri[element]] > 0.0)
        ok = w.sum() > 1.0e-10
        if ok:
            w /= w.sum()
        location = w @ pos if ok else pair
        shift = float(np.linalg.norm(location - np.array(p.coords[0])))
        corner = int(c.tri[element][np.argmin(np.linalg.norm(pos - pair, axis=1))])
        path = (
            LineString([p, Point(*location)]).difference(wet).length
            if shift > 1.0e-6
            else 0.0
        )
        admissible = bool(ok and distance <= 500.0 and shift <= 500.0)
        table[code] = {
            "name": obj["place"],
            "lon": obj["lon"],
            "lat": obj["lat"],
            "offset_m": distance,
            "offset_after_weighting_m": shift,
            "nearest_vertex": corner,
            "node_ids": c.tri[element].tolist(),
            "weights": w.tolist(),
            "triangle": element,
            "mapped_land_m": on_land,
            "weighted_land_m": path,
            "wet": bool(wet.covers(p)),
            "accepted": admissible,
            "strict": bool(
                admissible and shift <= 150.0 and path < 0.001 and wet.covers(p)
            ),
        }
    return table


def boundary(c, links):
    result = {}
    for key, edge in links.items():
        assert edge
        a, b = np.array(edge).T
        w = np.hypot(c.x[a] - c.x[b], c.y[a] - c.y[b])
        z = np.maximum(0.0, 0.5 * (c.depth[a] + c.depth[b]))
        result[key] = {
            "n": len(edge),
            "length_m": w.sum(),
            "positive_area_m2": w @ z,
            "blocked": int((z <= 0).sum()),
            "lat_min": min(np.minimum(c.lat[a], c.lat[b])),
            "lat_max": max(np.maximum(c.lat[a], c.lat[b])),
        }
    return result


def misses(g, c, keep):
    from matplotlib import tri

    test = tri.Triangulation(c.x, c.y, c.tri).get_trifinder()
    ids = g.tri[keep]
    x, y = g.x[ids].mean(axis=1), g.y[ids].mean(axis=1)
    absent = test(x, y) < 0
    area = mesh.tri_area(g.x, g.y, ids)
    graph = coo_matrix(
        (
            np.ones(len(ids[absent]) * 3),
            (ids[absent].ravel(), np.roll(ids[absent], 1, axis=1).ravel()),
        ),
        shape=(len(g.x), len(g.x)),
    )
    _, parts = connected_components(graph, directed=False)
    labels = parts[ids[absent, 0]]
    totals = np.bincount(labels, weights=area[absent])
    return {
        "omitted_count": int(absent.sum()),
        "extent_m2": sum(area[absent]),
        "largest_touching_m2": totals.max(initial=0.0),
        "touching_components_above_5_ha": int((totals >= 50000).sum()),
    }


def main():
    g = input_arrays()
    cfg = tomllib.loads((REGION / "bay.toml").read_text())["mesh"]
    assert (
        -125 < g.lon.min() < g.lon.max() < -120 and 36 < g.lat.min() < g.lat.max() < 40
    )
    assert np.all(g.node_area > 0.0)
    original = mesh_info(g, slice(None))
    original["node_area_m2"] = g.node_area.sum()
    original["area_relative"] = abs(original["area_m2"] / original["node_area_m2"] - 1)
    keep = np.all(g.lon[g.tri] < cfg["east_of"], axis=1)
    if "west_of" in cfg:
        keep &= np.all(g.lon[g.tri] > cfg["west_of"], axis=1)
    land = mesh.on_land(g, [entry["outline"] for entry in cfg["land"]])
    keep &= ~land
    wet, _ = geodata()
    shapely.prepare(wet)
    cut = mesh_info(g, keep)
    cut["map"] = shore(g, keep, wet)
    report = {
        "fine": original,
        "cut": cut,
        "island_exclusions": int(land.sum()),
        "cases": {},
    }
    save("mesh-audit", report)
    for name, repair in (("active", cfg["native_m2"]), ("unrepaired", None)):
        extra = []
        c = mesh.coarsen(g, keep, cfg["k"], cfg["min_m"], cfg["max_m"], repair, extra)
        edges = mesh.classify(c, cfg["open_sea"], cfg["handoffs"])
        slot = mesh_info(c, slice(None))
        slot["map"] = shore(c, slice(None), wet)
        slot["edges"] = boundary(c, edges)
        slot["repairs"] = extra
        slot["missing"] = misses(g, c, keep)
        slot["sites"] = supports(c, wet)
        slot["usable"] = bool(
            original["area_relative"] < 0.005
            and slot["components"] == 1
            and all(
                slot["edges"][i]["positive_area_m2"] > 0.0 for i in ("open", "delta")
            )
        )
        dest = WORK / (name + ".npz")
        c.with_triangles(g)
        c.save(dest)
        slot["cache_sha256"] = checksum(dest)
        report["cases"][name] = slot
        print(
            name,
            slot["usable"],
            slot["nodes"],
            slot["elements"],
            slot["missing"],
            flush=True,
        )
        save("mesh-audit", report)
    print(
        "source",
        original["area_relative"],
        "active",
        report["cases"]["active"]["edges"],
    )


if __name__ == "__main__":
    main()
