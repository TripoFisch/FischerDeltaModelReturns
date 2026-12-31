"""Extract the original time-varying controls on all nodes of each candidate fan."""
import json
from pathlib import Path
import sys

import numpy as np

from patch import patch, compress, load_inputs, SITES

PARENT = Path(__file__).resolve().parent.parent / "bay_current_layers_20261231"


def main(root, out):
    geo = json.loads((PARENT/"sections.json").read_bytes())
    info = json.loads((PARENT/"flowpack.json").read_bytes())
    m, fields, grid, index, _, _, support = load_inputs(root, "20261230T2100Z")
    for key in ("issue","step_s","grid_frames","start","end"):
        assert support[key] == info["support"][key], key
    cases = {site: patch(m, geo["sections"][site]["1"]) for site in SITES}
    focus = np.unique(np.concatenate([c[1] for seq in cases.values() for c in seq]))
    selected = np.flatnonzero(np.isin(m.tri, focus).any(axis=1))
    vertices = np.unique(m.tri[selected])
    with np.load(root.parent/"layers219/vectors.npz") as c:
        np.testing.assert_array_equal(c["grid"], grid)
    cols = compress(m, fields, index, support["step_s"], vertices)
    with out.open("xb") as dest:
        np.savez(dest, vertices=vertices, grid=grid, tri=m.tri, lon=m.lon, lat=m.lat,
                 depth=m.depth, level=fields["level"][:,vertices], **cols)
    print(len(vertices), "nodes", len(selected), "triangles", len(grid), "times")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
