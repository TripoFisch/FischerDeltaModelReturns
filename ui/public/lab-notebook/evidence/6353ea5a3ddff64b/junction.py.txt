"""Test local wet continuity around the three archived arms of node 216."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.ndimage import label
from surveys import landscape, positions
from terrain import UTM


def probe(wet, x, y, arm, limit):
    rows, cols = np.nonzero(wet)
    if not len(rows):
        return None
    dist = np.hypot(x[cols] - arm[0], y[rows] - arm[1])
    k = np.argmin(dist)
    if dist[k] > limit:
        return None
    return (int(rows[k]), int(cols[k])), float(dist[k])


def run(inputs, dest):
    x, y, z, _, _, _, lines, mapped, _, sha = landscape(inputs)
    g = json.loads((dest / "geometry.json").read_bytes())
    assert sha == g["receipt"]["water"]
    with ZipFile(inputs / "extract.zip") as f:
        meta = json.loads(f.read("geometry.json"))
    rec = next(v for v in meta["nodes"] if v["id"] == 216)
    center = UTM(rec["lon"], rec["lat"])
    iy, ix = positions(x, y, *center)
    branches = {e["id"]: e for e in meta["elements"] if 216 in (e["up"], e["down"])}
    assert set(branches) == {264, 265, 268}
    arms = {}
    for n, v in branches.items():
        sign = 1 if v["up"] == 216 else -1
        line = lines[n]
        assert (
            np.linalg.norm(np.array(line.coords[0 if sign == 1 else -1]) - center) < 0.1
        )
        arms[n] = [line.interpolate(sign * d).coords[0] for d in (100.0, 200.0)]
    output = {
        "node": 216,
        "position": [rec["lon"], rec["lat"]],
        "bed_m": float(z[iy, ix]),
        "mapped": bool(mapped[iy, ix]),
        "arms": arms,
        "levels": {},
    }
    d = np.hypot(x[None, :] - center[0], y[:, None] - center[1])
    assert (
        d[0].min() > 1000
        and d[-1].min() > 1000
        and d[:, 0].min() > 1000
        and d[:, -1].min() > 1000
    )
    for name, h in g["tables"]["264"][-1]["elevations"].items():
        wet = (np.abs(z) < 200) & (z < h["level_m"])
        r = output["levels"][name] = {"level_m": h["level_m"]}
        for kind, allowed in (("terrain", wet), ("mapped", wet & mapped)):
            s = r[kind] = {"distance_to_wet_m": float(d[allowed].min()), "arms": []}
            for i in (0, 1):
                candidates = {
                    n: probe(allowed, x, y, arm[i], branches[n]["width_m"])
                    for n, arm in arms.items()
                }
                modes = {}
                for radius in (300, 1000):
                    lab, _ = label(allowed & (d <= radius))
                    ids = [int(lab[q[0]]) if q else 0 for q in candidates.values()]
                    modes[str(radius)] = {
                        "complete": 0 not in ids and len(set(ids)) == 1,
                        "components": dict(zip(candidates, ids, strict=True)),
                    }
                s["arms"].append(
                    {
                        "distance_m": 100 * (i + 1),
                        "nearest": candidates,
                        "connected": modes,
                    }
                )
            print(
                name,
                kind,
                round(h["level_m"], 3),
                round(s["distance_to_wet_m"], 1),
                [[p["complete"] for p in a["connected"].values()] for a in s["arms"]],
                [
                    [round(p[1], 1) if p else None for p in a["nearest"].values()]
                    for a in s["arms"]
                ],
            )
    (dest / "junction.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
