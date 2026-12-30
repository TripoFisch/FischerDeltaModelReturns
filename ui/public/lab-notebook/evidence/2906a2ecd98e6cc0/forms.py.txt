"""Extract non-overlapping bed profiles tied to the native solver cells."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from replay import digest
from scipy.ndimage import label
from scipy.spatial import cKDTree
from surveys import landscape, positions
from terrain import DEM, LINES

LEGACY = (
    Path(__file__).resolve().parents[1] / "delta_holland_paths_20261230/results.json"
)

CHANNELS = (121, 264)
SUPPORT = {"zero": 0.0, "higher": 0.5, "exclude_pool": 0.0}


def section(depth, edge):
    a = np.asarray(depth, dtype=float)
    if not np.isfinite(a).all() or np.any(a <= 0):
        raise ValueError("Expected finite depths")
    shoal = a <= edge
    active = len(a) >= 10 and 0 < shoal.sum() < len(a)
    result = {"samples": len(a), "active": bool(active), "shallow_n": int(shoal.sum())}
    if not active:
        return {**result, "area": [0.0, 1.0], "relative_depth": [1.0, 1.0]}
    f = np.array([shoal.mean(), 1 - shoal.mean()])
    d = np.array([a[shoal].mean(), a[~shoal].mean()])
    return {
        **result,
        "area": f.tolist(),
        "sample_depth_m": d.tolist(),
        "relative_depth": (d / (f @ d)).tolist(),
    }


def bands(data):
    x, y, z, ch, p, pp, lines, mapped, origin, sha = data
    old = json.loads(LEGACY.read_bytes())
    sizes = {
        n: {
            int(v["cells"])
            for d in old.values()
            for v in d["runs"]["7"]["geometry"]
            if v["id"] == n
        }
        for n in CHANNELS
    }
    edge = -p["bottom_m"]
    grid = positions(x, y, *origin)
    previous = LEGACY.parent / "survey.json"
    checked = json.loads(previous.read_bytes())
    assert sha == checked["water"]
    receipt = {
        "terrain_sha256": DEM,
        "paths_sha256": LINES,
        "water_sha256": sha,
        "reference_sha256": digest(LEGACY),
        "bottom_m": -edge,
    }
    # Project only points near the two lines. Nearest line includes adjacent paths.
    rows, cols = np.nonzero(mapped & (np.abs(z) < 200) & (z < 0.5))
    xx, yy = x[cols], y[rows]
    points = sh.points(xx, yy)
    tree = sh.STRtree(list(lines.values()))
    ids, dist = tree.query_nearest(
        points, max_distance=160.0, return_distance=True, all_matches=False
    )
    candidate = np.array(list(lines))[ids[1]]
    index = ids[0]
    result = {}
    image = {}
    for name, level in SUPPORT.items():
        connected, _ = label(mapped & (z < level) & (np.abs(z) < 200))
        home = connected[grid]
        if home == 0:
            raise ValueError("Disconnected origin")
        result[name] = {}
        for n in CHANNELS:
            (count,) = sizes[n]
            half = ch[n]["width_m"] / 2
            line = lines[n]
            hit = (candidate == n) & (dist <= half)
            selected = index[hit]
            t = sh.line_locate_point(line, points[selected], normalized=True)
            iy, ix = rows[selected], cols[selected]
            use = (connected[iy, ix] == home) & (t > 0.0) & (t < 1.0)
            if name == "exclude_pool":
                separation = cKDTree(pp.T).query(np.column_stack([x[ix], y[iy]]))[0]
                use &= dist[hit] <= separation
            depth = level - z[iy[use], ix[use]]
            cell = np.floor(t[use] * count).astype(int)
            result[name][n] = [
                section(depth[cell == j], level + edge) for j in range(count)
            ]
            if name == "zero":
                image[n] = np.array([iy[use], ix[use], depth <= edge], int)
    return {"receipt": receipt, "profiles": result}, image


if __name__ == "__main__":
    data = landscape(Path(sys.argv[1]))
    out, _ = bands(data)
    dest = Path(sys.argv[2]) / "geometry.json"
    dest.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for name, profile in out["profiles"].items():
        for n, v in profile.items():
            print(
                name,
                n,
                sum(c["active"] for c in v),
                [(b["samples"], round(b["area"][0], 2)) for b in v],
            )
