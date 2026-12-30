"""Compute an exclusive section footprint and compare two conveyance limits."""

import json
import sys
from pathlib import Path

import numpy as np
from perimeter import NAMES, OLD, WINDOW, landscape, profile
from perimeter import ROOT as PRIOR
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent


def strips(path, info, wet, mask, n):
    """Use parallel Manning strips in each section, with sections in series."""
    d = np.r_[0.0, 10.0 * np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    rr, cc = np.nonzero(mask)
    _, nearest = cKDTree(path).query(np.column_stack([rr, cc]))
    count = len(info["width_m"])
    length = d[-1] / count
    ix = np.minimum((d[nearest] / length).astype(int), count - 1)
    h = wet[rr, cc]
    np.testing.assert_allclose(
        100.0 * np.bincount(ix, weights=h) / length, info["area_m2"]
    )
    k = 100.0 * np.bincount(ix, weights=h ** (5.0 / 3.0)) / (n * length)
    return {
        "parallel_conveyance_m3_s": k.tolist(),
        "parallel_friction": float(np.sum(length / k**2)),
    }


def profiles(inputs):
    old = json.loads((PRIOR / "geometry.json").read_bytes())
    _, _, z, _, _, _, _, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    z = z[WINDOW].astype(float)
    wet = np.where(mapped[WINDOW] & (z < 0.0) & (z > -200.0), -z, 0.0)
    paths = [np.asarray(old["path_rc"][k]) for k in NAMES]
    n = old["manning"]
    out = {}
    masks = []
    for width in (40, 100, 200):
        table, mask = profile(paths, wet, width, n)
        if width == 40:
            assert table == old["40"]
        for i, key in enumerate(NAMES):
            item = table[key]
            item.update(strips(paths[i], item, wet, mask == i, n))
        out[str(width)] = table
        masks.append(mask)
        print(
            width,
            [
                (
                    key,
                    round(v["volume_m3"]),
                    round(min(v["area_m2"])),
                    round(1.0 / v["friction"] ** 0.5),
                    round(1.0 / v["parallel_friction"] ** 0.5),
                )
                for key, v in table.items()
            ],
        )
    return out, wet, paths, masks


if __name__ == "__main__":
    data = profiles(Path(sys.argv[1]))[0]
    (Path(sys.argv[2]) / "sections.json").write_text(
        json.dumps(data, allow_nan=False, indent=2) + "\n"
    )
