"""Bed section and approach bearing with fixed endpoint sensitivity."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from passages import OLD
from surveys import landscape

ARMS = ("264", "265", "268")


def unit(v):
    mag = float(np.linalg.norm(v))
    return np.asarray(v) / mag if mag > 0 else None


def section(x, y, depth, point, tangent, width):
    """Connected width normal to the approach. No extrapolation past one width per side."""
    delta = 2.5
    n = int(width / delta)
    offset = np.arange(-n, n + 1) * delta
    nx, ny = -tangent[1], tangent[0]
    c = point[1] + np.rint(nx * offset / (x[1] - x[0])).astype(int)
    r = point[0] + np.rint(ny * offset / (y[1] - y[0])).astype(int)
    data = depth[r, c]
    assert data[n] > 0
    left = right = n
    while left > 0 and data[left - 1] > 0:
        left -= 1
    while right < 2 * n and data[right + 1] > 0:
        right += 1
    heights = data[left : right + 1]
    count = len(set(zip(r[left : right + 1], c[left : right + 1], strict=True)))
    return {
        "wet_width_m": delta * len(heights),
        "area_m2": float(delta * heights.sum()),
        "mean_depth_m": float(heights.mean()),
        "max_depth_m": float(heights.max()),
        "samples": count,
        "edge_limited": left == 0 or right == 2 * n,
    }


def survey(inputs):
    earlier = Path(__file__).resolve().parents[1] / "delta_franks_arms_20261230"
    profile = json.loads((earlier / "junction_depth.json").read_bytes())
    info = json.loads((OLD / "junction.json").read_bytes())
    x, y, z, _, _, _, _, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    with ZipFile(inputs / "extract.zip") as f:
        rows = json.loads(f.read("geometry.json"))["elements"]
    widths = {str(r["id"]): r["width_m"] for r in rows if str(r["id"]) in ARMS}
    out = {}
    for mode, series in profile.items():
        depth = np.where(
            (z < 0) & (z > -200) & (mapped if mode == "mapped" else True), -z, 0.0
        ).astype(float)
        plans = out[mode] = {}
        for name in ("nearest", "deep"):
            p = plans[name] = {}
            for arm in ARMS:
                points = [s[name]["points"][arm] for s in series]
                assert [s["along_m"] for s in series] == [100, 200]
                actual = np.array([[x[j], y[i]] for i, j in points])
                axis = unit(np.subtract(*info["arms"][arm][::-1]))
                step = actual[1] - actual[0]
                angle = unit(step)
                separation = float(np.linalg.norm(step))
                alignment = float(axis @ angle) if angle is not None else None
                available = bool(separation >= 20.0 and alignment > 0)
                # Keep the section normal to the common archived axis for a like-for-like area test.
                transects = [section(x, y, depth, v, axis, widths[arm]) for v in points]
                p[arm] = {
                    "position_m": actual.tolist(),
                    "axis": axis.tolist(),
                    "observed_vector": angle.tolist() if angle is not None else None,
                    "separation_m": separation,
                    "axis_dot": alignment,
                    "usable_bearing": available,
                    "nominal_width_m": widths[arm],
                    "sections": transects,
                    "mean_section_m2": float(
                        np.mean([t["area_m2"] for t in transects])
                    ),
                }
                print(
                    mode,
                    name,
                    arm,
                    "axis",
                    np.round(axis, 2),
                    "wet",
                    np.round(angle, 2) if angle is not None else None,
                    "separation",
                    round(separation),
                    available,
                    "widths",
                    widths[arm],
                    *[t["wet_width_m"] for t in transects],
                    "area",
                    *[round(t["area_m2"]) for t in transects],
                )
    return out


if __name__ == "__main__":
    result = survey(Path(sys.argv[1]))
    (Path(sys.argv[2]) / "sections.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
