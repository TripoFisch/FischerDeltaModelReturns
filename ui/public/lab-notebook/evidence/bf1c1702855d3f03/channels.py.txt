"""A clipped east window also contains disconnected ponds and Pacific coast."""

from pathlib import Path

import shapely

from history import CASES, domain, frozen, read, save, water
from outlines import main_parts, outline, project
from simplify import active_mesh


def split(domain, seed):
    assert domain.is_valid
    pieces = [g for g in shapely.get_parts(domain) if g.area > 0.0]
    primary = [g for g in pieces if g.contains(seed)]
    assert len(primary) == 1
    one = primary[0]
    other = domain.difference(one)
    assert abs(domain.area - other.area - one.area) < 0.1
    return {"main": one, "separate": other}


def audit(grid, mapped, reference):
    parts = {}
    for x, model in grid.items():
        for y, wet in mapped.items():
            parts[x + "_" + y] = main_parts(model.intersection(wet))
        parts[x + "_dry"] = main_parts(
            model.difference(mapped["main"]).difference(mapped["separate"])
        )
    for y, wet in mapped.items():
        parts["outside_" + y] = main_parts(
            wet.difference(grid["main"]).difference(grid["separate"])
        )
    a = sum(parts[k]["total_m2"] for k in parts if k.startswith("outside"))
    b = sum(parts[k]["total_m2"] for k in parts if k.endswith("dry"))
    h = sum(parts[k]["total_m2"] for k in parts) - a - b
    err = max(
        abs(a - reference["map_only"]["total_m2"]),
        abs(b - reference["model_only"]["total_m2"]),
        abs(h - reference["shared_m2"]),
    )
    assert err < 0.1
    return {
        "parts": parts,
        "discrepancy_m2": err,
        "mapped_m2": {k: v.area for k, v in mapped.items()},
        "model_m2": {k: v.area for k, v in grid.items()},
    }


def main():
    assert not Path("channels.json").exists()
    seed = project(shapely.Point(-122.427, 37.915))
    box = project(shapely.box(-123.12, 37.35, -121.83, 38.28)).intersection(
        shapely.box(544200, 4100000, 620000, 4300000)
    )
    shore = split(water().intersection(box), seed)
    survey = read("overlap.json")
    assert survey["lock"] == frozen("islands")
    raw, _, _ = domain()
    reference = None
    result = {}
    for name in ("full", "original", "cavity", "sleeve"):
        assert name in CASES
        surface, details = outline(active_mesh(name)[0], raw)
        assert details["oriented_and_valid"]
        grid = split(surface.intersection(box), seed)
        if reference is None:
            reference = grid
        d = max(reference[k].symmetric_difference(grid[k]).area for k in grid)
        report = audit(grid, shore, survey["cases"][name]["windows"]["bay"])
        result[name] = {
            "main_difference_or_separate_m2": d,
            "preserved": d < 0.1,
            **report,
        }
        print(
            name,
            "mapped main outside model",
            report["parts"]["outside_main"]["total_m2"],
            "model main beyond map",
            report["parts"]["main_dry"]["total_m2"],
        )
    save("channels", {"identity": frozen("channels"), "cases": result})


if __name__ == "__main__":
    main()
