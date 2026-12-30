"""Independently mask one crossing at a time to distinguish two parallel arms."""

import json
import sys
from pathlib import Path

import numpy as np
from connection import ARMS, WINDOW, Wet, measure
from passages import OLD
from scipy.ndimage import label
from surveys import landscape


def crosscut(wet, endpoint, axis):
    r, c = endpoint
    y, x = np.indices(wet.shape)
    stripe = wet & (np.abs((x - c) * axis[0] - (y - r) * axis[1]) <= 1.0)
    components, _ = label(stripe)
    slot = components[r, c]
    if slot == 0:
        raise ValueError("Dry crossing")
    return components == slot


def evaluate(depth, x, y, info, center, axis):
    pair = info["strip"]["ends"]
    if pair[0][0] >= pair[1][0]:
        raise ValueError("North and south reversed")
    north, south = [crosscut(depth > 0, point, axis) for point in pair]
    assert not (north & south).any()
    out = {
        "north": np.argwhere(north).tolist(),
        "south": np.argwhere(south).tolist(),
        "variants": {},
    }
    ends = info["anchors"]["end"]
    for block, excluded in (
        ("none", north & south),
        ("north", north),
        ("south", south),
        ("both", north | south),
    ):
        assert not any(excluded[tuple(i)] for i in ends)
        test = np.where(excluded, 0.0, depth)
        net = Wet(test, "short")
        paths = net.tree(ends)
        result = measure(paths, test, x, y, info["probes"], center)
        if paths is not None:
            for a in result["arms"].values():
                rr, cc = np.asarray(a.pop("path_rc")).T
                a["intersects"] = [
                    name
                    for name, mask in (("north", north), ("south", south))
                    if np.any(mask[rr, cc])
                ]
            result["total_m"] = sum(a["length_m"] for a in result["arms"].values())
        out["variants"][block] = result
    return out


def run(inputs, folder):
    recorder = json.loads((folder / "tree.json").read_bytes())
    x, y, z, _, _, _, _, water, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    reference = json.loads((OLD / "junction.json").read_bytes())
    axis = np.subtract(*reference["arms"]["264"][::-1])
    axis = axis / np.linalg.norm(axis)
    sy, sx = WINDOW
    x, y = x[sx], y[sy]
    z = z[sy, sx].astype(float)
    water = water[sy, sx]
    results = {}
    for name, info in recorder["masks"].items():
        wet = (z < 0) & (z > -200)
        if name == "mapped":
            wet &= water
        for minimum in (0, 1, 1.5):
            depth = np.where(wet & (-z >= minimum), -z, 0.0)
            row = evaluate(depth, x, y, info, recorder["center"], axis)
            results[f"{name}-{minimum}"] = row
            original = info["tests"][f"short-{minimum}-end"]
            test = row["variants"]["none"]
            if "problem" in original:
                assert original == test == {"problem": "disconnected"}
            else:
                assert original["meeting_m"] == test["meeting_m"]
                for n in ARMS:
                    assert (
                        original["arms"][n]["length_m"] == test["arms"][n]["length_m"]
                    )
            print(name, minimum, "cuts", len(row["north"]), len(row["south"]))
            for k, v in row["variants"].items():
                print(
                    k,
                    round(v.get("total_m", 0)),
                    round(v.get("shift_m", 0)),
                    v.get("problem", ""),
                    [
                        (s, round(t["length_m"]), t["intersects"], t["touches_edge"])
                        for s, t in v.get("arms", {}).items()
                    ],
                )
    (folder / "exclude.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
