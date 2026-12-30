"""Find the largest depth threshold through which all three arm probes still communicate."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from passages import OLD
from scipy.ndimage import label
from surveys import landscape, positions
from terrain import UTM


def bottleneck(depth, endpoints):
    """Maximize the minimum depth on a connected four-neighbor network."""
    if len(set(endpoints)) != len(endpoints):
        raise ValueError("Coincident probes")
    choices = np.unique(depth[depth > 0])
    lo, hi = -1, len(choices)
    while hi - lo > 1:
        mid = (hi + lo) // 2
        zones, _ = label(depth >= choices[mid])
        ids = {int(zones[p]) for p in endpoints}
        if len(ids) == 1 and 0 not in ids:
            lo = mid
        else:
            hi = mid
    return 0.0 if lo < 0 else float(choices[lo])


def evidence(inputs):
    p = json.loads((OLD / "junction.json").read_bytes())
    x, y, z, _, _, _, _, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    with ZipFile(inputs / "extract.zip") as f:
        archive = json.loads(f.read("geometry.json"))
    widths = {
        str(r["id"]): r["width_m"]
        for r in archive["elements"]
        if str(r["id"]) in p["arms"]
    }
    cx, cy = UTM(*p["position"])
    iy, ix = positions(x, y, cx, cy)
    sy, sx = slice(iy - 102, iy + 103), slice(ix - 102, ix + 103)
    x, y = x[sx], y[sy]
    z, mapped = z[sy, sx].astype(float), mapped[sy, sx]
    reach = np.hypot(x[None, :] - cx, y[:, None] - cy)
    distances = np.array(
        [
            [np.hypot(x[None, :] - a, y[:, None] - b) for a, b in v]
            for v in p["arms"].values()
        ]
    )
    valid = (z < 0) & (np.abs(z) < 200)
    result = {}
    for name, mask in (("mapped", valid & mapped), ("terrain", valid)):
        rows = []
        for i, obs in enumerate(p["levels"]["zero"][name]["arms"]):
            nearest = {
                k: (pt[0][0] - sy.start, pt[0][1] - sx.start)
                for k, pt in obs["nearest"].items()
            }
            nearest_arm = distances[:, i].argmin(axis=0)
            deep = {}
            for j, n in enumerate(p["arms"]):
                good = (nearest_arm == j) & (distances[j, i] <= widths[n] / 2.0) & mask
                if not np.any(good):
                    continue
                r, c = np.unravel_index(
                    np.argmin(np.where(good, z, np.inf)), good.shape
                )
                deep[n] = int(r), int(c)
            item = {"along_m": obs["distance_m"]}
            for case, points in (("nearest", nearest), ("deep", deep)):
                dep = {k: float(-z[a]) for k, a in points.items()}
                out = item[case] = {
                    "depth_m": dep,
                    "points": {
                        n: [int(q[0] + sy.start), int(q[1] + sx.start)]
                        for n, q in points.items()
                    },
                }
                if len(points) != 3:
                    continue
                for radius in (300, 1000):
                    depth = np.where(mask & (reach <= radius), -z, 0.0)
                    key = str(radius)
                    out[key] = {
                        "all_m": bottleneck(depth, list(points.values())),
                        "pairs_m": {
                            n + "-" + m: bottleneck(depth, [points[n], points[m]])
                            for n in points
                            for m in points
                            if n < m
                        },
                    }
                print(
                    name,
                    case,
                    obs["distance_m"],
                    np.round(list(dep.values()), 2),
                    out.get("300"),
                    out.get("1000", {}).get("all_m"),
                )
            rows.append(item)
        result[name] = rows
    return result


if __name__ == "__main__":
    result = evidence(Path(sys.argv[1]))
    (Path(sys.argv[2]) / "junction_depth.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
