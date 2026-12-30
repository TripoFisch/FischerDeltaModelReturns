"""Find continuous alternatives to dry sections without changing the hydraulic grid."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from width import CHANNELS, main

ROUTES = ("deep", "short")


def trace(depth, start, end, mode):
    wet = depth > 0.0
    ids = np.full_like(depth, -1, dtype=np.int32)
    y, x = np.nonzero(wet)
    ids[y, x] = np.arange(len(y))
    cost = np.ones(len(y)) if mode == "short" else depth[wet] ** (-5.0 / 3.0)
    pieces = []
    for dy, dx in ((0, 1), (1, 0), (1, -1), (1, 1)):
        yy, xx = y + dy, x + dx
        valid = (yy < wet.shape[0]) & (xx >= 0) & (xx < wet.shape[1])
        a, b, s, t = y[valid], x[valid], yy[valid], xx[valid]
        ok = wet[s, t] & wet[s, b] & wet[a, t]
        u, v = ids[a[ok], b[ok]], ids[s[ok], t[ok]]
        pieces.append((u, v, (cost[u] + cost[v]) * 0.5 * np.hypot(dy, dx)))
    a, b, c = (np.concatenate(r) for r in zip(*pieces, strict=True))
    adj = coo_matrix((c, (a, b)), shape=(len(y), len(y))).tocsr()
    source = ids[start]
    target = ids[end]
    if source < 0 or target < 0:
        raise ValueError("Dry endpoint")
    best, previous = dijkstra(
        adj, directed=False, indices=source, return_predecessors=True
    )
    if not np.isfinite(best[target]):
        raise ValueError("Disconnected corridor")
    path = [target]
    while path[-1] != source:
        path.append(previous[path[-1]])
    path.reverse()
    return y[path], x[path]


def route(line, rows, cols, z, x, y, width, mode):
    dist = sh.distance(line, sh.points(x[cols], y[rows]))
    viable = dist <= width
    candidate = np.zeros_like(z)
    yy, xx = rows[viable], cols[viable]
    candidate[yy, xx] = -z[yy, xx]
    nodes = []
    shift = []
    for node in (line.coords[0], line.coords[-1]):
        nd = np.hypot(x[xx] - node[0], y[yy] - node[1])
        k = np.argmin(nd)
        nodes.append((yy[k], xx[k]))
        shift.append(float(nd[k]))
    iy, ix = trace(candidate, *nodes, mode)
    moved = sh.LineString(np.column_stack((x[ix], y[iy])))
    dep = -z[iy, ix]
    out = {
        "move_m": shift,
        "width_m": width,
        "rows": iy.tolist(),
        "cols": ix.tolist(),
        "path_length_m": moved.length,
        "reference_length_m": line.length,
        "axis_gap_m": float(np.max(sh.distance(line, sh.points(x[ix], y[iy])))),
        "mean_depth_m": float(dep.mean()),
        "min_depth_m": float(dep.min()),
    }
    return moved, out


def remap(mode, x, y, z, mapped, ch, lines):
    nodes = {}
    r, c = np.nonzero(mapped & (z < 0.0) & (np.abs(z) < 200))
    for n in CHANNELS:
        lines[n], nodes[n] = route(lines[n], r, c, z, x, y, ch[n]["width_m"], mode)
    return nodes


if __name__ == "__main__":
    a, b, out = map(Path, sys.argv[1:4])
    for mode in ROUTES:
        result, _ = main(a, b, mode)
        (out / (mode + ".json")).write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n"
        )
        for n, r in result["routes"].items():
            print(mode, n, {k: v for k, v in r.items() if k not in ("rows", "cols")})
        for m, v in result["allocation"].items():
            print(
                m,
                v["volume_m3"],
                [
                    (k, sum(r["taken_m2"] for r in c), sum(r["taken_m3"] for r in c))
                    for k, c in v["channels"].items()
                ],
            )
