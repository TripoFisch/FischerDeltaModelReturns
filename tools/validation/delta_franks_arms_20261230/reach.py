"""Show whether a route goes around dry ground close to the junction or farther away."""

import json
import sys
from pathlib import Path

import numpy as np
from passages import OLD
from routes import trace
from scipy.ndimage import label
from surveys import landscape, positions
from terrain import UTM


def radius(wet, dist, points):
    rr = np.unique(dist[wet])
    a, b = -1, len(rr)
    while b - a > 1:
        mid = (a + b) // 2
        zone, _ = label(wet & (dist <= rr[mid]))
        ids = {int(zone[p]) for p in points}
        if len(ids) == 1 and 0 not in ids:
            b = mid
        else:
            a = mid
    if b == len(rr):
        return None
    return float(rr[b])


def analyze(inputs, folder):
    previous = json.loads((OLD / "junction.json").read_bytes())
    info = json.loads((folder / "junction_depth.json").read_bytes())
    x, y, z, _, _, _, _, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    center = UTM(*previous["position"])
    i, j = positions(x, y, *center)
    sy, sx = slice(i - 102, i + 103), slice(j - 102, j + 103)
    depth = -z[sy, sx].astype(float)
    d = np.hypot(x[sx][None, :] - center[0], y[sy][:, None] - center[1])
    wet = (depth > 0.0) & (depth < 200) & (d <= 1000.0)
    out = {}
    for mode, v in info.items():
        rows = out[mode] = []
        mask = wet if mode == "terrain" else wet & mapped[sy, sx]
        for probe in v:
            probes = {
                k: (p[0] - sy.start, p[1] - sx.start)
                for k, p in probe["deep"]["points"].items()
            }
            rec = {
                "distance_m": probe["along_m"],
                "probe_radius_m": {n: float(d[p]) for n, p in probes.items()},
                "at_zero_m": radius(mask, d, probes.values()),
                "at_one_m": radius(mask & (depth >= 1.0), d, probes.values()),
            }
            rows.append(rec)
            print(mode, rec)
            if probe["along_m"] != 100:
                continue
            for n, m in (("264", "265"), ("265", "268")):
                a, b = probes[n], probes[m]
                y0, x0 = trace(
                    np.where(mask & (depth >= 1.0), depth, 0.0), a, b, "short"
                )
                stats = {
                    "chord_m": float(10 * np.linalg.norm(np.subtract(a, b))),
                    "length_m": float(10 * np.hypot(np.diff(y0), np.diff(x0)).sum()),
                    "farthest_m": float(d[y0, x0].max()),
                    "minimum_depth_m": float(depth[y0, x0].min()),
                }
                print(n, m, stats)
                rec[n + "-" + m] = {
                    **stats,
                    "route": np.array([y0 + sy.start, x0 + sx.start]).T.tolist(),
                }
    return out


if __name__ == "__main__":
    result = analyze(*map(Path, sys.argv[1:3]))
    (Path(sys.argv[2]) / "access.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
