"""Area and edge checks on the unmodified mesh and three private alternatives."""

import json
import tomllib
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely
from fdmr_plugins.fvcom import mesh
from matplotlib import tri as mtri
from prism_mesh import PROJ, REGION, checksum, geodata
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from hydraulic_checks import native
from native_grid import WORK, boundary, input_arrays, mesh_info, save, shore, supports

CFG = tomllib.loads((REGION / "bay.toml").read_text())["mesh"]
THRESHOLD = CFG["native_m2"]
OUTLINES = [entry["outline"] for entry in CFG["land"]]


def links(tri):
    # Match oriented owners of sorted node pairs. Point contacts do not count.
    e = mesh.edges_of(tri)
    owner = np.tile(np.arange(len(tri)), 3)
    k = e[:, 0] * (int(e.max()) + 1) + e[:, 1]
    order = np.argsort(k)
    same = np.diff(k[order]) == 0
    assert not (same[1:] & same[:-1]).any()
    x, y = owner[order][:-1][same], owner[order][1:][same]
    graph = coo_matrix(
        (np.ones(len(x), np.int8), (x, y)), shape=(len(tri), len(tri))
    ).tocsr()
    return graph + graph.T


def contact(t):
    graph = links(t)
    _, tag = connected_components(graph, directed=False)
    return np.bincount(tag), tag


def cover(m, t):
    xy = np.column_stack((m.x, m.y))
    union = shapely.coverage_union_all(shapely.polygons(xy[t]))
    if not shapely.is_valid(union):
        raise ValueError(shapely.is_valid_reason(union))
    raw = mesh.tri_area(m.x, m.y, t).sum()
    assert abs(raw - union.area) < 1.0e-4
    return union


def independent(g, c, keep):
    # Keep the Matplotlib classification independent of the package locator.
    t = g.tri[keep]
    find = mtri.Triangulation(c.x, c.y, c.tri).get_trifinder()
    x, y = g.x[t].mean(axis=1), g.y[t].mean(axis=1)
    mask = find(x, y) < 0
    return np.flatnonzero(keep)[mask]


def islands(g, c, keep):
    t = g.tri[keep]
    points = mesh.island_points(g, t, mesh.boundary_pieces(t, g.x, g.y))
    locator = mesh.Locator(c.x, c.y, c.tri)
    inside = locator.find(points[:, 0], points[:, 1]) >= 0
    explicit = np.flatnonzero(mesh.on_land(g, OUTLINES))
    ix = g.tri[explicit]
    occupied = locator.find(g.x[ix].mean(axis=1), g.y[ix].mean(axis=1)) >= 0
    return {
        "probes": len(points),
        "occupied": int(inside.sum()),
        "cut_nominal": len(explicit),
        "cut_occupied": explicit[occupied].tolist(),
        "coarse_in_outline": int(mesh.on_land(c, OUTLINES).sum()),
    }


def exact(precise, c):
    if precise is None:
        return {"failure": "invalid source coverage"}
    try:
        candidate = cover(c, c.tri)
        left = precise.difference(candidate)
        added = candidate.difference(precise)
        assert abs((candidate.area - precise.area) - (added.area - left.area)) < 0.01
        return {
            "missing_m2": left.area,
            "largest_miss_m2": max(
                (p.area for p in shapely.get_parts(left)), default=0.0
            ),
            "added_m2": added.area,
            "largest_addition_m2": max(
                (p.area for p in shapely.get_parts(added)), default=0.0
            ),
        }
    except (ValueError, shapely.errors.GEOSException, AssertionError) as exc:
        return {"failure": str(exc)}


def audit_piece(g, ix, area, reachable, sites, edges):
    tri = g.tri[ix]
    n, tag = contact(tri)
    fields = mesh.tri_area(g.x, g.y, tri)
    v = np.unique(tri)
    xy = np.column_stack((g.x[v], g.y[v]))
    lo, hi = xy.min(axis=0), xy.max(axis=0)
    shape = shapely.minimum_rotated_rectangle(shapely.multipoints(xy))
    dims = np.linalg.norm(np.diff(np.array(shape.exterior.coords), axis=0), axis=1)
    lon, lat = g.lon[v], g.lat[v]
    x, y = PROJ.transform(lon, lat)

    def distance(site):
        ax, ay = PROJ.transform(site["lon"], site["lat"])
        return np.hypot(x - ax, y - ay).min()

    closest = min(sites, key=lambda k: distance(sites[k]))
    return {
        "first_triangle": ix[0],
        "area_m2": area,
        "reachable_m2": fields[reachable[ix]].sum(),
        "mean_lon": lon.mean(),
        "mean_lat": lat.mean(),
        "n_triangles": len(tri),
        "length_m": dims.max(),
        "width_m": dims.min(),
        "bounds_m": [lo.tolist(), hi.tolist()],
        "edge_components": len(n),
        "largest_edge_component_m2": np.bincount(tag, weights=fields).max(),
        "nearest_site": closest,
        "nearest_vertex_distance_m": distance(sites[closest]),
        "boundary_nodes": {k: int(np.isin(v, idx).sum()) for k, idx in edges.items()},
    }


def evaluate(g, c, keep, reachable, precise, wet):
    edge = mesh.classify(c, CFG["open_sea"], CFG["handoffs"])
    sites = supports(c, wet)
    boundaries = {k: c.fine_node[np.unique(v)] for k, v in edge.items()}
    p = mesh.missed_pieces(g, keep, c.x, c.y, c.tri)
    ids = np.concatenate([s for s, _ in p]) if p else np.empty(0, int)
    diff = np.setxor1d(ids, independent(g, c, keep))
    counts, _ = contact(c.tri)
    info = mesh_info(c, slice(None))
    dominant = [
        audit_piece(g, ix, area, reachable, sites, boundaries)
        for i, (ix, area) in enumerate(p)
        if i < 3 or area >= THRESHOLD
    ]
    info.update(
        {
            "map": shore(c, slice(None), wet),
            "island": islands(g, c, keep),
            "mesh_edge_components": len(counts),
            "outside_largest": int(counts.sum() - counts.max()),
            "edges": boundary(c, edge),
            "missing_n": len(ids),
            "missing_m2": sum(area for _, area in p),
            "mapped_omissions": dominant,
            "centroid_check_differences": diff.tolist(),
            "exact": exact(precise, c),
            "sites": sites,
        }
    )
    return info, ids


def create(g, keep, name):
    ring = name == "ring"
    rounds = mesh.REPAIR_ROUNDS * (2 if name == "twice" else 1)
    spacing = CFG["k"] * (0.5 if name == "dense" else 1)
    ledger = []
    if ring:
        active = np.flatnonzero(keep)
        graph = links(g.tri[active])
    lookup = mesh.missed_pieces

    def grown(*args):
        groups = lookup(*args)
        if not ring:
            return groups
        result = []
        for ix, area in groups:
            if area < THRESHOLD:
                break
            adjacent = graph[np.searchsorted(active, ix)].indices
            # Preserve the original area in the threshold and sort order.
            result.append((np.union1d(ix, active[adjacent]), area))
        return result

    with (
        patch.object(mesh, "missed_pieces", grown),
        patch.object(mesh, "REPAIR_ROUNDS", rounds),
    ):
        c = mesh.coarsen(
            g, keep, spacing, CFG["min_m"], CFG["max_m"], THRESHOLD, ledger
        )
    return c, {
        "group_count": len(ledger),
        "round_cap": rounds,
        "spacing_factor": spacing,
    }


def grade(item, ref, first):
    nominal = ref["nominal_positive_volume_m3"]
    extra = item["exact"].get("added_m2")
    baseline = first["exact"].get("added_m2")
    island = item["island"]
    before = first["island"]
    return {
        "edge_connected": item["mesh_edge_components"] == 1,
        "interfaces": all(
            e["positive_area_m2"] > 0 and not e["blocked"]
            for e in item["edges"].values()
        ),
        "all_stations": all(v["strict"] for v in item["sites"].values()),
        "volume": abs(item["nominal_positive_volume_m3"] / nominal - 1.0) < 0.01,
        "area": extra is not None
        and baseline is not None
        and extra < 0.01 * ref["area_m2"]
        and extra <= baseline + 0.01,
        "pockets": not any(
            z["reachable_m2"] >= THRESHOLD for z in item["mapped_omissions"]
        ),
        "probes": island["occupied"] == 0
        and not set(island["cut_occupied"]).difference(before["cut_occupied"])
        and island["coarse_in_outline"] <= before["coarse_in_outline"],
        "independent": not item["centroid_check_differences"],
    }


def main():
    for line in Path("pockets.sha256").read_text().splitlines():
        digest, f = line.split("  ", 1)
        assert checksum(Path(f)) == digest
    g = input_arrays()
    t = g.tri
    keep = np.all(g.lon[t] < CFG["east_of"], axis=1) & ~mesh.on_land(g, OUTLINES)
    assert "west_of" not in CFG
    ref = json.loads(Path("mesh-audit.json").read_text())["cut"]
    assert keep.sum() == ref["elements"]
    counts, tag = contact(t[keep])
    reachable = np.zeros(len(t), bool)
    reachable[keep] = tag == np.argmax(counts)
    index = {
        "cases": {},
        "components_fine": len(counts),
        "off_main_fine": int((keep & ~reachable).sum()),
    }
    try:
        precise = cover(g, t[keep])
    except (ValueError, shapely.errors.GEOSException, AssertionError) as exc:
        precise = None
        index["fine_failure"] = str(exc)
    wet, _ = geodata()
    shapely.prepare(wet)
    for name in ("active", "unrepaired", "twice", "dense", "ring"):
        if name in ("active", "unrepaired"):
            c = native(name)[0]
            setup = {}
        else:
            c, setup = create(g, keep, name)
        info, ids = evaluate(g, c, keep, reachable, precise, wet)
        info.update(setup)
        index["cases"][name] = info
        info["grade"] = grade(info, ref, index["cases"]["active"])
        info["pass"] = all(info["grade"].values())
        if name not in ("active", "unrepaired"):
            c.with_triangles(g)
            dest = WORK / ("geom-" + name + ".npz")
            c.save(dest)
            info["sha256"] = checksum(dest)
        np.save(WORK / ("missing-" + name + ".npy"), ids)
        print(name, info["grade"], info["exact"], flush=True)
        save("pockets", index)


if __name__ == "__main__":
    main()
