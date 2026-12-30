"""How sensitive is the deep path contrast to the chosen water and probes?"""

import json
import sys
from pathlib import Path

import numpy as np
from passages import OLD
from routes import trace
from surveys import landscape, positions
from terrain import UTM

PAIRS = (("264", "265"), ("264", "268"), ("265", "268"))


def journey(depth, a, b):
    """Avoid single-corner passages and never move an endpoint at low water."""
    chord = 10.0 * float(np.linalg.norm(np.subtract(a, b)))
    if depth[a] <= 0.0 or depth[b] <= 0.0:
        return {"chord_m": chord, "problem": "endpoint too shallow"}
    try:
        y0, x0 = trace(depth, a, b, "short")
    except ValueError as error:
        if str(error) != "Disconnected corridor":
            raise
        return {"chord_m": chord, "problem": "no connection within search"}
    length = float(10 * np.hypot(np.diff(y0), np.diff(x0)).sum())
    return {
        "chord_m": chord,
        "length_m": length,
        "directness": chord / length,
        "minimum_depth_m": float(depth[y0, x0].min()),
    }


def analyze(inputs):
    folder = Path(__file__).resolve().parents[1] / "delta_franks_arms_20261230"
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
    rows = []
    for mode, v in info.items():
        mask = wet if mode == "terrain" else wet & mapped[sy, sx]
        for probe in v:
            for choice in ("nearest", "deep"):
                coords = probe[choice]["points"]
                points = {
                    k: (p[0] - sy.start, p[1] - sx.start) for k, p in coords.items()
                }
                for minimum in (0.0, 1.0, 1.5):
                    layer = np.where(mask & (depth >= minimum), depth, 0.0)
                    routes = {
                        a + "-" + b: journey(layer, points[a], points[b])
                        for a, b in PAIRS
                    }
                    long = routes["264-265"].get("directness")
                    short = routes["265-268"].get("directness")
                    contrast = 1 - long / short if long and short else None
                    rows.append(
                        {
                            "mask": mode,
                            "distance_m": probe["along_m"],
                            "probe": choice,
                            "minimum_m": minimum,
                            "paths": routes,
                            "contrast": contrast,
                        }
                    )
    return rows


if __name__ == "__main__":
    result = analyze(Path(sys.argv[1]))
    (Path(sys.argv[2]) / "detours.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for a in result:
        print(
            a["mask"],
            a["distance_m"],
            a["probe"],
            a["minimum_m"],
            *[round(p.get("length_m", 0)) for p in a["paths"].values()],
            a["contrast"],
        )
