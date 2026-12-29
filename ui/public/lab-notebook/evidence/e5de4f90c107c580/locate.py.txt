"""Preserve every locator success. Certify misses by bounding box and full polygon."""

from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

import numpy as np
import shapely
from matplotlib import tri as mtri

from history import DIRECT, domain, frozen, mesh, native, read, save


def tri_quality(m, t):
    t = np.asarray(t)
    x, y = m.x[t], m.y[t]
    lengths = np.hypot(x - np.roll(x, 1, axis=1), y - np.roll(y, 1, axis=1))
    area = mesh.tri_area(m.x, m.y, t)
    return lengths.max(axis=1) ** 2 / (2 * area)


def fallback(c, x, y, initial):
    ix = np.flatnonzero(initial < 0)
    if not len(ix):
        return initial.copy(), 0
    poly = shapely.polygons(np.c_[c.x, c.y][c.tri])
    tree = shapely.STRtree(poly)
    points = shapely.points(x[ix], y[ix])
    a, b = tree.query(points)
    qualified = shapely.covers(poly[b], points[a])
    found = np.full(len(ix), len(poly), int)
    np.minimum.at(found, a[qualified], b[qualified])
    result = initial.copy()
    result[ix] = np.where(found == len(poly), -1, found)
    return result, len(a)


def synthetic():
    stretched = np.array([[0.0, 0.0], [200.0, 0.0], [0.0, 1.0]])
    triangles = [stretched]
    for k in range(20):
        triangles.append(np.array([[k, 2.0], [k + 0.4, 2.0], [k + 0.4, 2.4]]))
    vertices = np.vstack(triangles)
    c = SimpleNamespace(
        x=vertices[:, 0], y=vertices[:, 1], tri=np.arange(len(vertices)).reshape(-1, 3)
    )
    x, y = np.array(
        [[0.5, 0.8], [0.1, 1.5], [400.0, 10.0], [100.0, 0.5], [3.3, 2.15]]
    ).T
    before = mesh.Locator(c.x, c.y, c.tri).find(x, y)
    after, _ = fallback(c, x, y, before)
    assert before[0] == -1 and after[0] == 0 and after[1] == -1 and after[2] == -1
    assert after[3] == 0 and after[4] == 4
    return {"initial": before.tolist(), "exact": after.tolist()}


def inspect(g, c, keep):
    indices = np.flatnonzero(keep)
    ids = g.tri[indices]
    x, y = g.x[ids].mean(axis=1), g.y[ids].mean(axis=1)
    method = mesh.Locator(c.x, c.y, c.tri)
    begin = perf_counter()
    base = method.find(x, y)
    active = perf_counter()
    better, tested = fallback(c, x, y, base)
    after = perf_counter()
    assert np.array_equal(base[base >= 0], better[base >= 0])
    trial = mtri.Triangulation(c.x, c.y, c.tri).get_trifinder()
    check = trial(x, y)
    closed = perf_counter()
    missed = np.flatnonzero(base < 0)
    wide = base.copy()
    if len(missed):
        wide[missed] = method.find(x[missed], y[missed], k=64)
    assert np.all(better[base >= 0] == base[base >= 0])
    repaired = np.flatnonzero((base < 0) & (better >= 0))
    details = []
    for j in repaired:
        point = np.array([x[j], y[j]])
        centres = method.tree.data
        distances = np.linalg.norm(centres - point, axis=1)
        found = better[j]
        ids0 = ids[j : j + 1]
        area = float(mesh.tri_area(g.x, g.y, ids0)[0])
        details.append(
            {
                "fine_cell": int(indices[j]),
                "containing_triangle": int(found),
                "nearest": int(np.argmin(distances)),
                "centre_rank": 1 + int((distances < distances[found]).sum()),
                "distance_m": distances[found],
                "aspect": tri_quality(c, c.tri[found : found + 1])[0],
                "lon": np.mean(g.lon[ids0]),
                "lat": np.mean(g.lat[ids0]),
                "area_m2": area,
                "volume_m3": area * np.maximum(0.0, g.depth[ids0]).mean(),
                "wide_found": bool(wide[j] >= 0),
                "independent_found": bool(check[j] >= 0),
            }
        )
    info = {
        "centres": len(base),
        "base_misses": len(missed),
        "fallback_candidates": tested,
        "base_disagreements": indices[(base < 0) != (check < 0)].tolist(),
        "exact_disagreements": indices[(better < 0) != (check < 0)].tolist(),
        "wider_disagreements": indices[(wide < 0) != (check < 0)].tolist(),
        "remaining_misses": int(np.sum(better < 0)),
        "recovered": details,
        "timing_s": {
            "initial": active - begin,
            "repair": after - active,
            "independent": closed - after,
        },
    }
    return info, indices[better < 0]


def main():
    assert not Path("location.json").exists()
    lock = frozen("shore")
    trial = synthetic()
    g, keep, main = domain()
    old = native()[0]
    info, absent = inspect(g, old, keep)
    prior = read(DIRECT / "pockets.json")["cases"]["active"][
        "centroid_check_differences"
    ]
    assert prior == info["base_disagreements"]
    small = np.flatnonzero(keep & ~main)
    assert len(small) == 4
    removed = small[np.isin(small, absent)]
    info.update(
        unchanged_off_main=removed.tolist(),
        passed=bool(np.array_equal(removed, small) and not info["exact_disagreements"]),
    )
    save("location", {"identity": lock, "synthetic": trial, "active": info})
    print(info)


if __name__ == "__main__":
    main()
