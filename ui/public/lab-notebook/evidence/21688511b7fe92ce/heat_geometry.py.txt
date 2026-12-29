"""Wet masks and temperature station support on the original and two alternate meshes."""

import os
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely as sh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.ops import nearest_points

from pier_sources import lock, read, save

RIMS = Path(os.environ["RIMS"])
ARCHIVE = Path(os.environ["NAIP"])
with chdir(RIMS), patch.dict(os.environ, {"ST": str(ARCHIVE)}):
    import history
    from simplify import active_mesh

PROJ = history.grids.PROJ
LIMIT = 0.1
STAGE = np.cos(np.pi * np.arange(16) / 8)
STAGE[np.abs(STAGE) < 1.0e-10] = 0


def sea_connected(m, edges, depth):
    wet = depth >= LIMIT
    graph = history.mesh.edges_of(m.tri)
    a, b = graph[wet[graph].all(1)].T
    mat = coo_matrix((np.ones(len(a)), (a, b)), shape=(len(wet),) * 2)
    _n, labels = connected_components(mat.tocsr(), directed=False)
    sea = np.unique(edges["open"])
    assert wet[sea].all()
    valid = np.isin(labels, labels[sea]) & wet
    return valid, {
        "active_count": int(valid.sum()),
        "other_wet": int((wet & ~valid).sum()),
        "components": len(np.unique(labels[wet])),
    }


def clipped(x, h):
    records = []
    for j in range(3):
        i = (j + 1) % 3
        if h[j] >= LIMIT:
            records.append(x[j])
        if (h[j] < LIMIT) != (h[i] < LIMIT):
            frac = (LIMIT - h[j]) / (h[i] - h[j])
            records.append(x[j] + frac * (x[i] - x[j]))
    return sh.Polygon(records) if len(records) >= 3 else sh.Polygon()


def nearest(x, polygons, xy, m, h, active):
    valid = np.flatnonzero(active[m.tri].any(axis=1))
    q = sh.Point(x)
    dist = sh.distance(polygons[valid], q)
    best = np.inf
    result = None
    for j in np.argsort(dist):
        if dist[j] >= best:
            break
        cell = valid[j]
        nodes = m.tri[cell]
        wet = clipped(xy[nodes], h[nodes])
        if wet.is_empty or wet.area < 1.0e-9:
            continue
        d = q.distance(wet)
        if d < best:
            best = d
            end = nearest_points(q, wet)[1]
            result = {"cell": int(cell), "distance_m": d, "utm_m": [end.x, end.y]}
    assert result
    return result


def lattice(step):
    n = int(1000 / step)
    pos = (
        np.array(
            [
                (x, y)
                for x in range(-n, n + 1)
                for y in range(-n, n + 1)
                if x * x + y * y <= n * n
            ],
            float,
        )
        * step
    )
    radius = np.linalg.norm(pos, axis=1)
    return pos[np.argsort(radius)]


def memberships(xy, m, points, tree):
    ids, cells = tree.query(sh.points(points), predicate="intersects")
    chosen = np.full(len(points), -1, int)
    chosen[ids] = cells
    rows = np.flatnonzero(chosen >= 0)
    nodes = m.tri[chosen[rows]]
    now = points[rows, None, :]
    bounds = xy[nodes] - now
    sys = np.concatenate((bounds, np.ones((*bounds.shape[:2], 1))), axis=2)
    w = np.linalg.inv(sys)[:, 2, :]
    assert np.min(w, initial=0.0) >= -1.0e-8
    assert np.max(abs((w[:, :, None] * bounds).sum(1)), initial=0.0) < 1.0e-5
    return chosen, nodes, rows, w


def inspect(m, edges, coords, water):
    xy = np.column_stack(PROJ.transform(m.lon, m.lat))
    cells = sh.polygons(xy[m.tri])
    tree = sh.STRtree(cells)
    result = {"nodes": len(xy), "elements": len(cells), "fields": {}}
    fields = {"hydraulic": m.depth}
    if m.node_depth is not None:
        fields["node"] = m.node_depth
    for name, depth in fields.items():
        assert np.isfinite(depth).all()
        networks = [sea_connected(m, edges, depth + s) for s in STAGE]
        datum = networks[4][0]
        row = result["fields"][name] = {
            "networks": [n[1] for n in networks],
            "sites": {},
        }
        for site, geography in coords.items():
            x = np.array(PROJ.transform(*geography))
            rep = row["sites"][site] = {
                "utm_m": x.tolist(),
                "nearest": nearest(x, cells, xy, m, depth, datum),
            }
            for spacing in (25, 50):
                shift = lattice(spacing)
                points = x + shift
                mapped = sh.intersects_xy(water, *points.T)
                chosen, nodes, keep, w = memberships(xy, m, points, tree)
                h = np.zeros(len(points))
                h[keep] = (w * depth[nodes]).sum(1)
                wet = np.zeros((len(STAGE), len(points)), bool)
                for j, ((mask, _), stage) in enumerate(
                    zip(networks, STAGE, strict=True)
                ):
                    wet[j, keep] = mask[nodes].any(1) & (h[keep] + stage >= LIMIT)
                if spacing == 25:
                    rep.update(
                        mapped=bool(mapped[0]),
                        contains=int(chosen[0]) if chosen[0] >= 0 else None,
                        inside_depth_m=float(h[0]) if chosen[0] >= 0 else None,
                        zero_wet=bool(wet[4, 0]),
                        wet_phases=int(wet[:, 0].sum()),
                        mean_if_wet_m=float(h[0] + STAGE[wet[:, 0]].mean())
                        if wet[:, 0].any()
                        else None,
                    )
                    assert (rep["nearest"]["distance_m"] < 1.0e-6) == rep["zero_wet"]
                for radius in (250, 1000):
                    mask = np.linalg.norm(shift, axis=1) <= radius
                    overlap = wet[4] & mapped & mask
                    wet_h = (h + STAGE[:, None])[wet & mask]
                    rep[f"{spacing}m_step_{radius}m"] = {
                        "samples": int(mask.sum()),
                        "mapped": float(mapped[mask].mean()),
                        "wet": float(wet[4, mask].mean()),
                        "both": float(overlap.sum() / mask.sum()),
                        "phase_wet": float(wet[:, mask].mean()),
                        "min_wet": float(wet[:, mask].mean(1).min()),
                        "max_wet": float(wet[:, mask].mean(1).max()),
                        "mean_wet_m": float(wet_h.mean()) if wet_h.size else None,
                    }
            print(
                name,
                site,
                rep["mapped"],
                rep["wet_phases"],
                round(rep["nearest"]["distance_m"], 1),
                rep["inside_depth_m"],
                flush=True,
            )
    return result


def main():
    coords = read("clock")["positions"]
    ledger = {
        "identity": lock("geometry"),
        "stage_m": STAGE.tolist(),
        "positions": coords,
        "grids": {},
    }
    wet = history.water()
    for model in ("original", "sleeve", "full"):
        with chdir(RIMS):
            m, edges, _ = active_mesh(model)
        ledger["grids"][model] = inspect(m, edges, coords, wet)
    save("geometry.json", ledger)


if __name__ == "__main__":
    main()
