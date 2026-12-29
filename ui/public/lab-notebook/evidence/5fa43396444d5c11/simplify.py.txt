"""Geometry audit of the fine support, prior production algorithm and two cavity grids."""

import sys
import time
from pathlib import Path

import numpy as np

import cavity
import locate
from history import (
    CASES,
    CFG,
    DIRECT,
    WORK,
    digest,
    domain,
    frozen,
    grids,
    mesh,
    modes,
    native,
    pieces,
    pressure,
    read,
    save,
    water,
)


def active_mesh(name):
    assert name in CASES
    if name == "original":
        return native()
    descriptor = read("edges-" + name + ".json")
    src = WORK / descriptor["file"]
    assert descriptor["identity"] == frozen("shore")
    assert src.name == name + ".npz" and digest(src) == descriptor["sha256"]
    grid = mesh.Coarse.load(src)
    edges = mesh.classify(grid, CFG["open_sea"], CFG["handoffs"])
    return grid, edges, descriptor


def geometry(source, grid, keep, main, target, wet):
    info = grids.mesh_info(grid, slice(None))
    reference = grids.mesh_info(source, main)
    footprint = pieces.exact(target, grid)
    search, residual = locate.inspect(source, grid, keep)
    lost = residual[main[residual]]
    island = pieces.islands(source, grid, main)
    direct = mesh.classify(grid, CFG["open_sea"], CFG["handoffs"])
    sections = grids.boundary(grid, direct)
    sites = grids.supports(grid, wet)
    wave = pressure.NativeWave(grid, direct)
    usable = modes.summarize(wave, {"sites": sites})
    count, _ = pieces.contact(grid.tri)
    border = mesh.boundary_edges(grid.fine_node[grid.tri])
    real = mesh.boundary_edges(source.tri[main])
    old = read(DIRECT / "pockets.json")["cases"]["active"]
    comparison = grids.shore(grid, slice(None), wet)
    aspect = locate.tri_quality(grid, grid.tri)
    at_edge = np.unique(mesh.boundary_edges(grid.tri))
    wet_count = np.sum(grid.depth[grid.tri] > 0, axis=1)
    volume = abs(
        info["nominal_positive_volume_m3"] / reference["nominal_positive_volume_m3"]
        - 1.0
    )
    raw = grid.fine_node[grid.tri]
    old_dry = source.tri[main]
    old_dry = old_dry[np.min(source.depth[old_dry], axis=1) <= 0.0]
    dry = raw[np.min(grid.depth[grid.tri], axis=1) <= 0.0]
    same_dry = np.array_equal(
        np.unique(np.sort(dry, axis=1), axis=0),
        np.unique(np.sort(old_dry, axis=1), axis=0),
    )
    checks = {
        "one_domain": len(count) == 1,
        "coast_unchanged": bool(np.array_equal(border, real)),
        "mixed_unchanged": bool(same_dry),
        "area": max(
            footprint.get("missing_m2", np.inf), footprint.get("added_m2", np.inf)
        )
        <= 0.1,
        "coverage": len(lost) == 0 and not search["exact_disagreements"],
        "stations": len(sites) == 10
        and all(v["strict"] for v in sites.values())
        and all(usable.values()),
        "boundaries": all(
            sections[k]["positive_area_m2"] > 0 and not sections[k]["blocked"]
            for k in ("open", "delta")
        ),
        "islands": not set(island["cut_occupied"]) - set(old["island"]["cut_occupied"])
        and island["occupied"] == 0,
        "volume": bool(volume <= 0.01),
    }
    reduced = bool(len(grid.x) <= 0.75 * reference["nodes"])
    detail = {
        "min_prism_m3": wave.volume.min(),
        "active_prism_m3": wave.volume.sum(),
        "nominal_prism_error": volume,
        "active_area_m2": wave.area.sum(),
        "active_triangles": len(wave.tri),
        "mixed": int(np.sum(wet_count == 2)),
        "inactive": int(np.sum(wet_count < 2)),
        "inactive_positive_vertices": int(np.sum(wave.positive & ~wave.live)),
        "max_gradient_m_inverse": np.max(np.linalg.norm(wave.grad, axis=2)),
        "extreme_depth_m": np.quantile(wave.depth, [0, 0.01, 0.99, 1]).tolist(),
        "aspect_quantiles": np.quantile(aspect, [0, 0.5, 0.95, 0.99, 1]).tolist(),
        "shore_nodes": len(at_edge),
        "components": len(count),
    }
    return {
        "mesh": info,
        "water": detail,
        "exact": footprint,
        "location": search,
        "islands": island,
        "main_misses": len(lost),
        "map": comparison,
        "edges": sections,
        "sites": sites,
        "support": usable,
        "tests": checks,
        "eligible": bool(all(checks.values())),
        "smaller": reduced,
        "accepted": bool(all(checks.values()) and reduced),
    }


def calculate(name):
    assert name in CASES
    filename = "edges-" + name
    assert not Path(filename + ".json").exists()
    key = frozen("shore")
    assert read("baseline.json")["lock"] == key
    g, keep, main = domain()
    target = pieces.cover(g, g.tri[main])
    original = native()[0]
    start = time.monotonic()
    details = None
    if name == "original":
        grid = original
    else:
        if name == "full":
            t = cavity.ccw(g, g.tri[main])
        else:
            t, details = cavity.simplify(g, main, original.fine_node, name == "sleeve")
        grid = cavity.make(g, main, t)
    elapsed = time.monotonic() - start
    report = geometry(g, grid, keep, main, target, water())
    report["setup"] = {"seconds": elapsed, "interior": details}
    report["identity"] = key
    if name != "original":
        file = WORK / (name + ".npz")
        assert not file.exists()
        grid.save(file)
        report.update(file=file.name, sha256=digest(file))
    save(filename, report)
    print(
        name,
        elapsed,
        len(grid.x),
        len(grid.tri),
        report["tests"],
        report["location"]["base_misses"],
        report["exact"],
        report["water"]["nominal_prism_error"],
        flush=True,
    )


if __name__ == "__main__":
    for case in sys.argv[1:]:
        calculate(case)
