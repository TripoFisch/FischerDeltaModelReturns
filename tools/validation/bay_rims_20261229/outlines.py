"""Separate exact grid-edge agreement from the independent shoreline overlay."""

from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer

from history import CFG, domain, frozen, grids, mesh, read, save, water
from simplify import active_mesh

INVERSE = Transformer.from_crs(32610, 4326, always_xy=True)


def project(g):
    return shapely.transform(g, grids.PROJ.transform, interleaved=False)


def main_parts(region):
    pieces = shapely.get_parts(region)
    keep = [p for p in pieces if p.area > 0.0]
    keep.sort(key=lambda p: -p.area)
    result = []
    for p in keep[:8]:
        centroid = p.centroid
        representative = p.representative_point()
        result.append(
            {
                "area_m2": p.area,
                "centroid_lonlat": INVERSE.transform(centroid.x, centroid.y),
                "inside_lonlat": INVERSE.transform(representative.x, representative.y),
            }
        )
    return {"count": len(keep), "total_m2": region.area, "largest": result}


def compare(shared, terrain):
    model_only = shared.difference(terrain)
    map_only = terrain.difference(shared)
    wet = shared.intersection(terrain).area
    error = max(
        abs(terrain.area - wet - map_only.area),
        abs(shared.area - wet - model_only.area),
    )
    assert error <= 0.1
    return {
        "model_only": main_parts(model_only),
        "map_only": main_parts(map_only),
        "shared_m2": wet,
        "model_m2": shared.area,
        "map_m2": terrain.area,
        "error_m2": error,
    }


def outline(grid, source):
    xy = np.column_stack(grids.PROJ.transform(grid.lon, grid.lat))
    faces = xy[grid.tri]
    a, b, c = faces.transpose(1, 0, 2)
    orient = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (
        c[:, 0] - a[:, 0]
    )
    signs = np.sign(orient)
    folded = np.flatnonzero(signs != np.sign(np.median(signs)))
    triangles = shapely.polygons(faces)
    covered = shapely.coverage_union_all(triangles)
    ok = bool(covered.is_valid and not len(folded))
    if not ok:
        covered = shapely.union_all(triangles)
    assert covered.is_valid
    islands = {}
    for row in CFG["land"]:
        polygon = project(shapely.Polygon(row["outline"]))
        assert polygon.is_valid
        cuts = np.flatnonzero(mesh.on_land(source, [row["outline"]]))
        targets = source.tri[cuts]
        x, y = grids.PROJ.transform(
            source.lon[targets].mean(1), source.lat[targets].mean(1)
        )
        included = cuts[shapely.intersects_xy(covered, x, y)]
        hit = np.flatnonzero(mesh.on_land(grid, [row["outline"]]))
        island_cover = polygon.intersection(covered).area
        islands[row["name"]] = {
            "cut": cuts.tolist(),
            "cut_occupied": included.tolist(),
            "new_centres": hit.tolist(),
            "island_m2": polygon.area,
            "model_m2": island_cover,
            "fraction": island_cover / polygon.area,
        }
    return covered, {
        "oriented_and_valid": ok,
        "opposite_or_zero": folded.tolist(),
        "multiple_overlap_m2": shapely.area(triangles).sum() - covered.area,
        "islands": islands,
    }


def main():
    assert not Path("overlap.json").exists()
    g, _, _ = domain()
    clipped = project(shapely.box(-123.12, 37.35, -121.83, 38.28))
    # The prism experiments use the same UTM east coordinate for the entrance.
    gates = clipped.intersection(shapely.box(544200, 4100000, 620000, 4300000))
    shore = water()
    panels = {}
    reference = None
    for name in ("full", "original", "cavity", "sleeve"):
        c, _, _ = active_mesh(name)
        geometry, summary = outline(c, g)
        if reference is None:
            reference = geometry
        disagreement = reference.symmetric_difference(geometry).area
        stations = read("edges-" + name + ".json")["sites"]
        regions = {
            key: compare(geometry.intersection(bounds), shore.intersection(bounds))
            for key, bounds in (("box", clipped), ("bay", gates))
        }
        centres = sum(len(t["new_centres"]) for t in summary["islands"].values())
        recovered = sum(len(t["cut_occupied"]) for t in summary["islands"].values())
        accepted = bool(
            disagreement < 0.1
            and centres == recovered == 0
            and summary["oriented_and_valid"]
        )
        panels[name] = {
            **summary,
            "difference_m2": disagreement,
            "windows": regions,
            "centre_count": centres,
            "original_probes_hit": recovered,
            "passes": accepted,
            "gauges": len(stations),
        }
        print(name, round(disagreement, 2), centres, recovered, accepted, flush=True)
    save(
        "overlap",
        {
            "lock": frozen("islands"),
            "cases": panels,
            "water": grids.checksum(grids.REGION / "display_water.json"),
            "explicit": grids.checksum(grids.REGION / "bay.toml"),
        },
    )


if __name__ == "__main__":
    main()
