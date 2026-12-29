"""Trace candidate meter-to-mesh paths. Never bridge an observed gap in the mask."""

from contextlib import chdir

import numpy as np
import rasterio
import shapely as sh
from matplotlib import pyplot as plt
from rasterio.features import geometry_mask
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from heat_geometry import PROJ, RIMS, active_mesh, clipped, history, sea_connected
from pier_sources import ST, lock, read, save, sha


def sea_footprint():
    with chdir(RIMS):
        m, edges, _ = active_mesh("full")
    pos = np.column_stack(PROJ.transform(m.lon, m.lat))
    connected = sea_connected(m, edges, m.depth)[0]
    valid = np.flatnonzero(connected[m.tri].any(axis=1))
    full = np.flatnonzero(connected[m.tri].all(axis=1))
    part = np.setdiff1d(valid, full)
    extra = [clipped(pos[nodes], m.depth[nodes]) for nodes in m.tri[part]]
    nominal = sh.coverage_union_all(sh.polygons(pos[m.tri[full]]))
    if not extra:
        return nominal
    return sh.union_all([nominal, *extra])


def routes(mask, wet, radius):
    eligible = mask & (radius <= 30)
    if not eligible.any():
        return {"status": "no source pixel"}, None
    origin = np.unravel_index(np.argmin(np.where(eligible, radius, np.inf)), mask.shape)
    start = origin[0] * mask.shape[1] + origin[1]
    tagged = {"origin_m": float(radius[origin]), "origin_rc": list(map(int, origin))}
    margin = 3.0 * ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    interior = ndimage.label(mask)[0]
    broad = ndimage.label(mask, structure=np.ones((3, 3), bool))[0]
    details = {}
    shape = mask.shape
    path = None
    for method in ("plain", "wide", "diagonal"):
        graph = interior if method != "diagonal" else broad
        active = graph == graph[origin]
        sources = active & wet
        if not sources.any():
            details[method] = {
                "status": "disconnected",
                "area_m2": int(9 * active.sum()),
            }
            continue
        targets = np.flatnonzero(sources)
        # Exclude pixels farther from the origin than the whole window only
        # by the connected-component label. No corridor width is imposed.
        edges = []
        directions = [(1, 0), (0, 1)]
        if method == "diagonal":
            directions.extend(((1, 1), (1, -1)))
        penalty = (
            1 + 25.0 / np.maximum(3.0, margin) if method == "wide" else np.ones(shape)
        )
        for dr, dc in directions:
            valid = active & np.roll(active, (-dr, -dc), axis=(0, 1))
            if dr:
                valid[-1, :] = False
            if dc:
                valid[:, -1 if dc > 0 else 0] = False
            a = np.flatnonzero(valid)
            b = a + dr * shape[1] + dc
            w = 1.5 * np.hypot(dr, dc) * (penalty.ravel()[a] + penalty.ravel()[b])
            edges.append((a, b, w))
        i, j, w = (np.concatenate(part) for part in zip(*edges, strict=True))
        adjacency = csr_matrix((w, (i, j)), shape=(mask.size, mask.size))
        dist, prev = dijkstra(
            adjacency, directed=False, indices=start, return_predecessors=True
        )
        end = int(targets[dist[targets].argmin()])
        assert np.isfinite(dist[end])
        traversal = [end]
        while traversal[-1] != start:
            p = int(prev[traversal[-1]])
            assert p >= 0 and len(traversal) < mask.size
            traversal.append(p)
        line = np.column_stack(np.unravel_index(traversal[::-1], shape))
        length = float(3.0 * np.linalg.norm(np.diff(line, axis=0), axis=1).sum())
        delta = line[-1] - line[0]
        loose = margin.ravel()[traversal]
        record = {
            "status": "reached",
            "length_m": length,
            "cost": float(dist[end]),
            "end_rc": line[-1].tolist(),
            "east_m": int(3 * delta[1]),
            "north_m": int(-3 * delta[0]),
            "direct_m": float(np.linalg.norm(delta) * 3),
            "min_clear_m": float(loose.min()),
            "median_clear_m": float(np.median(loose)),
            "touches_edges": bool((line == 0).any() or (line == len(mask) - 1).any()),
            "trace_rc_every_tenth_pixel": line[::10].tolist(),
        }
        if method == "wide":
            path = line
        details[method] = record
        del adjacency, dist, prev, edges, i, j, w
    return {"status": "tests", **tagged, **details}, path


def plot(site, pixels, mapped, wet, water, paths, info):
    rgb = np.moveaxis(pixels[:3], 0, -1)
    fig, axes = plt.subplots(1, 2, figsize=(14, 7), dpi=130, layout="constrained")
    for ax in axes:
        ax.imshow(rgb)
        ax.scatter(599.5, 599.5, edgecolor="#ff1072", facecolor="none", s=100, lw=1.5)
        ax.plot((40, 140), (1140, 1140), lw=4, color="white")
        ax.text(40, 1100, "300 m", color="white")
        ax.set_axis_off()
    axes[0].set_title("USGS " + site + " · 2022 NAIP, 3 m sampling")
    ax = axes[1]
    ax.contour(mapped, levels=[0.5], colors=["#80dfff"], linewidths=0.6)
    ax.contour(wet, levels=[0.5], colors=["#ffe17d"], linewidths=1.0)
    ax.contour(water, levels=[0.5], colors=["#b8ff77"], linewidths=0.25)
    for name, color in (
        ("mapped", "#0095ff"),
        ("central", "#ff426d"),
        ("agree", "white"),
    ):
        if paths[name] is not None:
            row, col = paths[name].T
            ax.plot(col, row, lw=1, color=color)
    ax.set_title("Mapped water in blue · model in gold · index in green")
    fig.suptitle(info["credit"], fontsize=9)
    target = ST / "lab" / ("shore-" + site + ".png")
    assert not target.exists()
    fig.savefig(target)
    plt.close(fig)
    return {"file": target.name, "sha256": sha(target)}


def one(site, info, images, nominal, shore):
    data = images["records"][site + "_tile"]
    assert data["usable"]
    source = ST / "lab" / data["name"]
    assert sha(source) == data["sha256"]
    scene = info["views"][site]
    with rasterio.open(source) as f:
        assert f.crs.to_epsg() == 32610 and f.width == f.height == 1200 and f.count == 4
        assert np.allclose(f.res, (3.0, 3.0)) and np.allclose(
            tuple(f.bounds), scene["bounds"], atol=0.05, rtol=0.0
        )
        transform = f.transform
        raw = f.read()
        valid = (f.dataset_mask() > 0) & (raw.max(axis=0) > 0)
    assert valid.mean() > 0.95
    g, ir = raw[[1, 3]].astype(float)
    pct = (g - ir) / np.maximum(g + ir, 1.0)
    eligible = (g > 30) & (ir < 120) & valid

    def pixels(x):
        area = x.intersection(sh.box(*scene["bounds"]))
        return (
            geometry_mask([area], g.shape, transform, invert=True)
            if not area.is_empty
            else np.zeros(g.shape, bool)
        )

    wet = pixels(nominal)
    mapped = pixels(shore)
    tests = {
        key: eligible & (pct > q)
        for key, q in (("relaxed", -0.08), ("central", 0.0), ("strict", 0.08))
    }
    tests["mapped"] = mapped
    tests["agree"] = mapped & tests["central"]
    x, y = scene["point"]
    cc, rr = (~transform) * (x, y)
    row, col = np.ogrid[:1200, :1200]
    radius = np.hypot(col + 0.5 - cc, row + 0.5 - rr) * 3.0
    ref = read("geometry")["grids"]["full"]["fields"]["hydraulic"]["sites"][site]
    closest = ref["nearest"]
    far = np.asarray(closest["utm_m"])
    points = np.linspace(np.array([x, y]), far, 1 + int(np.ceil(closest["distance_m"])))
    sample = np.array([(~transform) * tuple(q) for q in points]).astype(int)
    assert np.all((sample >= 0) & (sample < 1200))
    answer = {
        "valid_fraction": float(valid.mean()),
        "source_dates": images["records"][site + "_index"]["dates"],
        "mesh_gap_m": closest["distance_m"],
        "masks": {},
    }
    views = {}
    for name, ok in tests.items():
        coverage = {r: float(ok[radius <= r].mean()) for r in (15, 45, 150)}
        hit = ok[sample[:, 1], sample[:, 0]]
        trace, views[name] = routes(ok, wet, radius)
        answer["masks"][name] = {
            "fraction": coverage,
            "line_fraction": float(hit.mean()),
            "path": trace,
        }
        print(
            site,
            name,
            round(coverage[45], 2),
            round(hit.mean(), 2),
            trace.get("plain", {}).get("length_m"),
            flush=True,
        )
    answer["private"] = plot(site, raw, mapped, wet, tests["central"], views, info)
    return answer


def main():
    info = read("aerial")
    images = read("images")
    result = {"identity": lock("corridor"), "sites": {}}
    nominal = sea_footprint()
    shore = history.water()
    for site in info["views"]:
        result["sites"][site] = one(site, info, images, nominal, shore)
    save("corridor.json", result)


if __name__ == "__main__":
    main()
