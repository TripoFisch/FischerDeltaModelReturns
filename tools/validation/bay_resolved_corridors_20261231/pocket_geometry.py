"""Identify true omitted components, deliberate land and map support independently."""

import json
import tomllib
from hashlib import sha256
from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from audit import save
from corridor_flux import BAYS, setup, wall_labels
from corridor_inputs import parser
from pyproj import Transformer

MAP_SHA = "a88cf7d04a0e10accf2dc4ba5e200e670305873c0b54b708a0fb0e7570542dbf"
BAY_SHA = "f6eed3e399d3d0cf19a789d56940959495b6c1bb1996043f51df0ab5f613dff6"


def arguments():
    p = parser()
    p.add_argument("--region", type=str, required=True)
    return p.parse_args()


def footprint(grid):
    triangles = shapely.polygons(grid.xy[grid.tri])
    water = shapely.coverage_union_all(triangles)
    ensure(
        shapely.is_valid(water) and abs(water.area - shapely.area(triangles).sum()) < 1e-4,
        "invalid footprint",
    )
    return water


def original_boundary(env):
    t, o = env.t, env.o
    roles = wall_labels(env)
    external = np.flatnonzero(~t.shared)
    mapped = np.flatnonzero((o.degree == 1) & ~roles.wall)
    uncertain = env.shore.sea | env.shore.upstream | env.shore.uncertain
    segments = np.stack((t.points[uncertain], t.points[t.next[uncertain]]), axis=1)
    lines = shapely.linestrings(np.concatenate((segments, o.points[mapped])))
    return SimpleNamespace(roles=roles, external=external, openings=shapely.STRtree(lines))


def vectors(env, wall, feature):
    t, s = env.t, env.s
    o = env.o
    select = np.flatnonzero(wall.roles.wall[s.edge])
    edge = s.edge[select]
    normal = o.n[edge] * wall.roles.out[edge, None]
    xy = env.data.fine.xy[s.nodes[select]]
    first = np.einsum("ki,kij->kj", s.a[select], xy)
    last = np.einsum("ki,kij->kj", s.b[select], xy)
    midpoint = (first + last) / 2
    # Identify exact coasts before displacing a transverse point.
    n = len(t.degree)

    def pair(x, y):
        return np.minimum(x, y) * n + np.maximum(x, y)

    exterior = pair(t.node[wall.external], t.node[t.next[wall.external]])
    same = np.zeros(len(edge), bool)
    for k in range(3):
        flat = (s.a[select, k] == 0) & (s.b[select, k] == 0)
        key = pair(s.nodes[select, (k + 1) % 3], s.nodes[select, (k + 2) % 3])
        same |= flat & np.isin(key, exterior)

    def owner(amount):
        p = midpoint + normal * amount
        i, j = feature.query(shapely.points(p), predicate="within")
        ensure(len(np.unique(i)) == len(i), "overlapping omitted water")
        assigned = np.full(len(edge), -1, int)
        assigned[i] = j
        return assigned

    one, two = owner(0.0001), owner(0.001)
    accepted = (one == two) & (one >= 0) & ~same
    ambiguous = ~(accepted | same)
    uncertain = np.unique(np.r_[one[ambiguous], two[ambiguous]])
    uncertain = uncertain[uncertain >= 0]
    return SimpleNamespace(
        ix=select,
        edge=edge,
        normal=normal,
        coincident=same,
        active=accepted,
        owner=one,
        ambiguous=ambiguous,
        withhold=uncertain,
        first=first,
        last=last,
    )


def partition(env):
    f = footprint(env.data.fine)
    w = footprint(env.data.mesh)
    omitted = shapely.difference(f, w)
    pieces = shapely.get_parts(omitted)
    ensure(np.all(shapely.is_valid(pieces)), "invalid pocket")
    area = shapely.area(pieces)
    order = np.argsort(-area, kind="stable")
    shapes = pieces[order]
    area = area[order]
    lost = w.difference(f).area
    ensure(abs(lost - np.sum(env.o.area - env.area)) < 1e-3, "different support masses")
    ensure(abs(f.area - w.area + lost - area.sum()) < 1e-3, "lost footprint")
    wall = original_boundary(env)
    index = shapely.STRtree(shapes)
    crossing = vectors(env, wall, index)
    ids = crossing.owner[crossing.active]
    intersects = wall.openings.query(shapes, predicate="dwithin", distance=0.001)[0]
    uncertain = np.zeros(len(shapes), bool)
    uncertain[crossing.withhold] = True
    opened = np.zeros_like(uncertain)
    opened[intersects] = True
    size = np.bincount(ids, minlength=len(area))
    tiny = area <= 1e-5
    use = ~(tiny | opened | uncertain) & (size > 0)
    region = np.full(len(area), -1, int)
    source = env.regions[wall.roles.owner[crossing.edge[crossing.active]]]
    for key in np.unique(ids):
        values = np.unique(source[ids == key])
        region[key] = values[0] if len(values) == 1 else -2
    return SimpleNamespace(
        shapes=shapes,
        index=index,
        area=area,
        wall=wall,
        line=crossing,
        open=opened,
        uncertain=uncertain,
        use=use,
        regions=region,
        tiny=tiny,
        count=size,
        lost=lost,
        source_area=f.area,
        retained_area=w.area,
    )


def checks(env, part):
    x = part.line
    return {
        "count": len(part.area),
        "whole_source_km2": part.source_area / 1e6,
        "whole_retained_km2": part.retained_area / 1e6,
        "unsupported_retained_km2": part.lost / 1e6,
        "omitted_km2": float(part.area.sum() / 1e6),
        "opened": int(part.open.sum()),
        "unclaimed": int(np.sum(part.count == 0)),
        "small": int(part.tiny.sum()),
        "uncertain": int(part.uncertain.sum()),
        "eligible": int(part.use.sum()),
        "eligible_km2": float(part.area[part.use].sum() / 1e6),
        "covered_segments": len(x.ix),
        "exact_coast": int(x.coincident.sum()),
        "outside_supported": int(x.active.sum()),
        "unresolved_segments": int(x.ambiguous.sum()),
        "unresolved_m": float(env.s.L[x.ix[x.ambiguous]].sum()),
    }


def geography(part, root):
    from pathlib import Path

    folder = Path(root)
    b = (folder / "bay.toml").read_text()
    raw = (folder / "display_water.json").read_bytes()
    ensure(
        sha256(b.encode()).hexdigest() == BAY_SHA and sha256(raw).hexdigest() == MAP_SHA,
        "other land masks",
    )
    geo = json.loads(raw)
    ensure(geo["scope"] == "display-only", "unidentified map")
    tr = Transformer.from_crs(4326, 26942, always_xy=True)

    def project(g):
        return shapely.transform(g, tr.transform, interleaved=False)

    tiles = project(shapely.from_geojson(json.dumps(geo["geojson"])))
    valid_before = bool(shapely.is_valid(tiles))
    if not valid_before:
        tiles = shapely.make_valid(tiles)
    pieces = shapely.get_parts(shapely.get_parts(tiles))
    choose = part.use
    base = part.shapes[choose]
    ids = np.flatnonzero(choose)
    # Clip each map tile to the local part of the Bay, avoiding the cost of
    # overlaying the full statewide coastline against every small polygon.
    width = 4000.0
    xy = shapely.get_coordinates(shapely.centroid(base))
    grid = np.floor(xy / width).astype(int)
    index = shapely.STRtree(pieces)
    area = np.zeros(len(part.area))
    for pair in np.unique(grid, axis=0):
        use = np.all(grid == pair, axis=1)
        local = base[use]
        box = shapely.box(*shapely.total_bounds(local))
        hits = index.query(box)
        if len(hits):
            mask = shapely.union_all(shapely.intersection(pieces[hits], box))
            area[ids[use]] = shapely.area(shapely.intersection(local, mask))
    land = tomllib.loads(b)["mesh"]["land"]
    mapped = {}
    for item in land:
        polygon = project(shapely.Polygon(item["outline"]))
        if not polygon.is_valid:
            polygon = shapely.make_valid(polygon)
        mapped[item["name"]] = polygon
    islands = shapely.union_all(list(mapped.values()))
    overlap = shapely.area(shapely.intersection(part.shapes, islands))
    ensure(np.max(area - part.area) < 1e-4, "overlay excess")
    ratio = np.divide(area, part.area, out=np.zeros_like(area), where=part.area > 0)
    return SimpleNamespace(
        mapped=area,
        land=overlap,
        fraction=ratio,
        islands=list(mapped),
        map_valid=valid_before,
        provenance=geo["provenance"],
    )


def classes(part, location):
    clean = location.land <= 1e-5
    return {
        "eligible": part.use,
        "screened_water": part.use & clean & (location.fraction >= 0.90),
        "uncertain_map": part.use & clean & (location.fraction > 0.10) & (location.fraction < 0.90),
        "low_water": part.use & clean & (location.fraction <= 0.10),
        "deliberate_land": part.use & ~clean,
    }


def geography_summary(env, part, loc):
    groups = classes(part, loc)
    out = {}
    for name, mask in groups.items():
        out[name] = {}
        for k in ("all", *BAYS):
            use = mask if k == "all" else mask & (part.regions == BAYS.index(k) + 1)
            out[name][k] = {
                "n": int(use.sum()),
                "km2": float(part.area[use].sum() / 1e6),
                "map_km2": float(loc.mapped[use].sum() / 1e6),
                "island_km2": float(loc.land[use].sum() / 1e6),
            }
    return {
        "support": checks(env, part),
        "map_sha256": MAP_SHA,
        "bay_sha256": BAY_SHA,
        "initial_valid": loc.map_valid,
        "credit": loc.provenance["attribution"],
        "islands": loc.islands,
        "results": out,
    }


if __name__ == "__main__":
    a = arguments()
    env = setup(a)
    part = partition(env)
    location = geography(part, a.region)
    save(a.out, geography_summary(env, part, location))
