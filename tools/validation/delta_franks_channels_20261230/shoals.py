"""Identify shallow connections, keeping all three original geographic anchors."""

import json
import sys
from pathlib import Path

import numpy as np
from connection import ARMS, WINDOW
from passages import OLD
from routes import trace
from scipy.ndimage import label
from surveys import landscape

GROUPS = ((0, 1), (0, 2), (1, 2), (0, 1, 2))


def limits(depth, anchors, radius):
    """Largest threshold with a common component hitting every target neighborhood."""
    rr, cc = np.indices(depth.shape)
    masks = [
        np.nonzero((rr - r) ** 2 + (cc - c) ** 2 <= (radius / 10.0) ** 2)
        for r, c in anchors
    ]
    cache = {}
    choices = np.unique(depth[depth > 0.0])
    result = {}
    for group in GROUPS:
        key = "-".join(ARMS[i] for i in group)
        left, right = -1, len(choices)
        while right - left > 1:
            mid = (right + left) // 2
            if mid not in cache:
                ids, _ = label(depth >= choices[mid])
                cache[mid] = [set(ids[mask]) - {0} for mask in masks]
            if set.intersection(*(cache[mid][i] for i in group)):
                left = mid
            else:
                right = mid
        result[key] = float(choices[left]) if left >= 0 else 0.0
    return result


def candidate(depth, a, b, level):
    """Include the two required side cells at each diagonal step in the shoal check."""
    r, c = trace(np.where(depth >= level, depth, 0.0), tuple(a), tuple(b), "short")
    path = np.column_stack((r, c))
    supports = np.concatenate(
        (path, np.column_stack((r[:-1], c[1:])), np.column_stack((r[1:], c[:-1])))
    )
    required = np.unique(supports, axis=0)
    h = depth[tuple(required.T)]
    assert h.min() == level
    return {
        "distance_m": float(10 * np.linalg.norm(np.diff(path, axis=0), axis=1).sum()),
        "restricting_rc": required[h == level].tolist(),
        "edge": bool(
            np.any((required == 0) | (required == np.asarray(depth.shape) - 1))
        ),
    }


def study(inputs, folder):
    x, y, z, _, _, _, _, water, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    z = z[WINDOW].astype(float)
    water = water[WINDOW]
    saved = json.loads((folder / "tree.json").read_bytes())
    sy, sx = WINDOW
    cx, cy = saved["center"]
    reach = np.hypot(y[sy][:, None] - cy, x[sx][None, :] - cx)
    result = {}
    for mask, item in saved["masks"].items():
        depth = np.where(
            (z < 0) & (z > -200) & (water if mask == "mapped" else True), -z, 0.0
        )
        for name, anchors in item["anchors"].items():
            fixed = limits(depth, anchors, 0)
            flexible = limits(depth, anchors, 100.0)
            tests = result[f"{mask}-{name}"] = {
                "fixed_m": fixed,
                "within100_m": flexible,
                "shortest": {},
            }
            if name != "end":
                local = np.where(reach <= 1200.0, depth, 0.0)
                narrow = limits(local, anchors, 0)
                assert all(narrow[key] <= v for key, v in fixed.items())
                tests["local_m"] = narrow
                tests["local_paths"] = {}
                for pair, level in narrow.items():
                    if pair.count("-") != 1 or level == 0:
                        continue
                    a, b = [anchors[ARMS.index(n)] for n in pair.split("-")]
                    check = candidate(local, a, b, level)
                    check["distance_to_node_m"] = [
                        float(reach[i, j]) for i, j in check["restricting_rc"]
                    ]
                    tests["local_paths"][pair] = check
                print(
                    mask,
                    name,
                    "local",
                    np.round(list(narrow.values()), 3),
                    [
                        (n, round(v["distance_m"]), int(min(v["distance_to_node_m"])))
                        for n, v in tests["local_paths"].items()
                    ],
                )
            for pair, level in fixed.items():
                if pair.count("-") != 1:
                    continue
                a, b = [anchors[ARMS.index(n)] for n in pair.split("-")]
                tests["shortest"][pair] = candidate(depth, a, b, level)
            print(
                mask,
                name,
                "fixed",
                np.round(list(fixed.values()), 3),
                "nearby",
                np.round(list(flexible.values()), 3),
                "limiting",
                [
                    (k, v["restricting_rc"][:3], v["edge"])
                    for k, v in tests["shortest"].items()
                ],
            )
    (folder / "shoals.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    study(*map(Path, sys.argv[1:3]))
