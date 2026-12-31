"""Map repair sensitivity and independent transfer aggregation."""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from audit import save
from bounds import shape, traces
from check_bounds import projected
from corridor_flux import BAYS, edge_product, setup, simpson
from dual import flux, integrator, recover
from pocket_geometry import arguments, classes, geography, partition
from pyproj import Transformer
from scipy import sparse
from transit import quadrature


def individual(env, part, loc):
    path = Path(env.a.region) / "display_water.json"
    features = json.loads(path.read_bytes())["geojson"]["features"]
    ensure(
        len(features) == 7
        and all(v["properties"].get("study") == "marsh-water-20261230" for v in features[1:]),
        "unsupported supplement",
    )
    tr = Transformer.from_crs(4326, 26942, always_xy=True)
    base = shapely.from_geojson(json.dumps(features[0]["geometry"]))
    main = shapely.transform(shapely.get_parts(base), tr.transform, interleaved=False)
    extra = shapely.transform(
        shapely.from_geojson(np.array([json.dumps(v["geometry"]) for v in features[1:]])),
        tr.transform,
        interleaved=False,
    )
    initial = ~shapely.is_valid(main)
    main[initial] = shapely.make_valid(main[initial])
    extra = shapely.make_valid(extra)
    index = shapely.STRtree(main)
    ids = np.flatnonzero(part.use)
    geom = part.shapes[ids]
    tile = np.floor(shapely.get_coordinates(shapely.centroid(geom)) / 4000).astype(int)
    first = np.zeros(len(part.area))
    second = np.zeros(len(part.area))
    for pair in np.unique(tile, axis=0):
        mask = np.all(tile == pair, axis=1)
        local = geom[mask]
        box = shapely.box(*shapely.total_bounds(local))
        match = index.query(box)
        mapped = shapely.union_all(shapely.intersection(main[match], box))
        first[ids[mask]] = shapely.area(shapely.intersection(local, mapped))
        amended = shapely.union_all([mapped, *shapely.intersection(extra, box)])
        second[ids[mask]] = shapely.area(shapely.intersection(local, amended))
    valid = part.use & (loc.land <= 1e-5)
    select = [valid & (v >= 0.90 * part.area) for v in (loc.mapped, first, second)]
    result = {}
    for key in ("all", *BAYS):
        region = part.use if key == "all" else part.use & (part.regions == BAYS.index(key) + 1)
        result[key] = {
            "water": [int(np.sum(region & choice)) for choice in select],
            "area_m2": [float(np.sum(part.area[region & choice])) for choice in select],
            "changed_base": int(np.sum(region & (select[0] != select[1]))),
            "changed_supplement": int(np.sum(region & (select[1] != select[2]))),
            "max_overlap_change_m2": float(np.max(abs((first - loc.mapped)[region]), initial=0)),
        }
    return {
        "base_polygons": len(main),
        "initial_invalid": int(initial.sum()),
        "extra": len(extra),
        "regions": result,
    }


def fluxes(env, part):
    x = part.line
    o, s = env.o, env.s
    ids = x.ix
    reduced = SimpleNamespace(
        edge=np.arange(len(ids)),
        cell=s.cell[ids],
        nodes=s.nodes[ids],
        a=s.a[ids],
        b=s.b[ids],
        L=s.L[ids],
    )
    seg = SimpleNamespace(L=reduced.L, n=x.normal)
    op = integrator(reduced, env.t, seg)
    aggregated = sparse.csr_matrix(
        (np.ones(len(ids)), (x.edge, np.arange(len(ids)))), shape=(len(o.L), len(ids))
    )
    verified = {k: [] for k in ("issued", "bounded", "closed")}
    assembled = {k: [] for k in verified}
    pieces = {k: [] for k in verified}
    for original in quadrature(env.cases):
        r = projected(original, env.c, env.z)
        h = env.data.fine.bed + r.z
        u = r.velocity
        tr = traces(env.t, h, u)
        coarse = env.published_bed + r.level
        for key, values in verified.items():
            if key == "issued":
                fine = edge_product(
                    coarse,
                    r.released,
                    o.nodes[x.edge],
                    x.normal,
                    env.segments.a[ids],
                    env.segments.b[ids],
                    reduced.L,
                )
                # Compare a complete retained-edge calculation in canonical
                # orientation with the independently selected wall segments.
                all_segments = edge_product(
                    coarse,
                    r.released,
                    o.nodes[s.edge],
                    o.n[s.edge],
                    env.segments.a,
                    env.segments.b,
                    s.L,
                )
                total = np.bincount(s.edge, all_segments, minlength=len(o.L))
            else:
                initial = recover(
                    env.t, h, u, "linear", env.shore.bank if key == "closed" else None
                )
                q, _ = shape(env.t, initial, tr, "limiter")
                fine = flux(op, q)
                total = flux(env.operator, q)
            target = total * part.wall.roles.out * part.wall.roles.wall
            error = float(np.max(abs(aggregated @ fine - target)))
            ensure(error < 1e-6, "unverified edge sum")
            values.append(error)
            pieces[key].append(fine)
            assembled[key].append(target)
    return {k: (np.stack(assembled[k]), np.stack(pieces[k]), max(verified[k])) for k in verified}


def transfer(env, part, loc):
    x = part.line
    roles = part.wall.roles
    eligible = x.active & part.use[x.owner]
    outside = x.active & ~eligible
    ensure(not np.any(x.ambiguous), "unmatched support")
    classes_by_link = {k: eligible & m[x.owner] for k, m in classes(part, loc).items()}
    raw = fluxes(env, part)
    out = {}
    for key, mask in {
        "all": np.ones(len(env.o.area), bool),
        **{k: env.masks[k] for k in BAYS},
    }.items():
        edges = roles.wall.copy()
        edges[roles.wall] &= mask[roles.owner[roles.wall]]
        pieces = edges[x.edge]
        region = {}
        for k, (coarse, sub, err) in raw.items():

            def avg(y):
                return float(simpson(abs(y)).sum(1).mean())

            same = avg(sub[:, pieces & x.coincident])
            unclaimed = avg(sub[:, pieces & outside])
            retained = avg(coarse[:, edges])
            source = avg(sub[:, pieces])
            screened = {}
            for name, choose in classes_by_link.items():
                rows = pieces & choose
                grouping = sparse.csr_matrix(
                    (np.ones(rows.sum()), (x.owner[rows], np.arange(rows.sum()))),
                    shape=(len(part.area), rows.sum()),
                )
                amounts = sub[:, rows]
                screened[name] = {
                    "gross": avg(amounts),
                    "pocket_net": avg((grouping @ amounts.T).T),
                }
            ensure(
                abs(same + unclaimed + screened["eligible"]["gross"] - source) < 1e-6,
                "lost bank transfer",
            )
            region[k] = {
                "coarse_gross": retained,
                "segment_gross": source,
                "coincident": same,
                "external": unclaimed,
                "max_integral_error_m3_s": err,
                "pocket": screened,
            }
        out[key] = region
    return out


if __name__ == "__main__":
    a = arguments()
    env = setup(a)
    part = partition(env)
    loc = geography(part, a.region)
    save(a.out, {"map": individual(env, part, loc), "transfer": transfer(env, part, loc)})
