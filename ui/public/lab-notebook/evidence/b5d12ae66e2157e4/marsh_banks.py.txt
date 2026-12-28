"""Derive connected bank fractions, never infer a bed from flat lidar water."""

import json

import numpy as np
import shapely as sh
from scipy.ndimage import binary_propagation
from scipy.spatial import cKDTree
from terrain import HERE, axes, height

LEVELS = np.arange(0.5, 3.25, 0.05)


def profiles(j, ax, frames=None):
    line, spec = ax[j]
    # Corridor two nominal widths from the line. Cut the domain at the
    # nearest reach to avoid borrowing the other slough's salt inventory.
    limit = 2 * spec["width_m"]
    x0, y0, x1, y1 = line.bounds
    x, y = np.meshgrid(
        np.arange(int(x0 - limit), int(x1 + limit) + 1),
        np.arange(int(y0 - limit), int(y1 + limit) + 1),
    )
    streams = []
    for k, (l, r) in ax.items():
        if line.distance(l) > limit * 2:
            continue
        f = np.linspace(0, 1, int(l.length) + 2)
        pts = sh.get_coordinates(l.interpolate(f, normalized=True))
        streams.append(np.c_[pts, f, np.full(len(f), k)])
    paths = np.vstack(streams)
    dist, idx = cKDTree(paths[:, :2]).query(np.c_[x.ravel(), y.ravel()], workers=1)
    assigned = (paths[idx, 3].reshape(x.shape) == j) & (dist.reshape(x.shape) <= limit)
    n = {489: 5, 490: 11}[j]
    owner = np.minimum((paths[idx, 2] * n).astype(int), n - 1).reshape(x.shape)
    bed = height("t19.tif", x, y)
    land = height("solano.tif", x, y)
    # Lidar values around the water surface carry no bed information.
    # The 2 m DEM supplies the subtidal seed. Unknown DWR cells are
    # excluded from both alternatives. Tidal storage begins above 0.5 m.
    active = assigned & np.isfinite(bed) & np.isfinite(land)
    start = active & (dist.reshape(x.shape) <= spec["width_m"] / 2) & (bed < 0.5)
    assert start.any()
    wetcore = binary_propagation(start, mask=active & (bed < 0.5))
    core = np.bincount(owner[wetcore], minlength=n)
    assert min(core) > 0
    results = {
        "domain": int(assigned.sum()),
        "supported": int(active.sum()),
        "width_limit_m": limit,
        "core_m2": core.tolist(),
        "bank_m2": {},
    }
    for name, z in [("lidar", land), ("dwr", bed)]:
        table = []
        for level in LEVELS:
            wet = binary_propagation(wetcore, mask=active & ((z <= level) | wetcore))
            # Exclude flattened water even if it does not agree with DWR.
            banks = wet & ~wetcore & (z > 0.5)
            if frames is not None and name == "lidar":
                if np.isclose(level, 1.5):
                    frames[j] = [x, y, wetcore, banks]
                if np.isclose(level, 2.0):
                    frames[j].append(banks)
            table.append(np.bincount(owner[banks], minlength=n).tolist())
        assert np.all(np.diff(table, axis=0) >= 0)
        results["bank_m2"][name] = table
    return results


if __name__ == "__main__":
    db = axes()
    table = {str(j): profiles(j, db) for j in (489, 490)}
    table["stages"] = LEVELS.tolist()
    (HERE / "marsh-geometry.json").write_text(json.dumps(table, indent=1) + "\n")
    for k in ("489", "490"):
        a = table[k]
        print(
            k,
            a["domain"],
            a["supported"],
            a["core_m2"],
            [np.sum(np.array(v), 1)[::10].tolist() for v in a["bank_m2"].values()],
        )
