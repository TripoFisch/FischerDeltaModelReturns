"""Conservative remapping of the resolved wet depth into overlapping triangles."""

import sys
from pathlib import Path
from time import monotonic

import numpy as np
import shapely

from history import WORK, digest, frozen, modes, pressure, read, save, tests
from simplify import active_mesh


def integrate(fine, coarse, levels):
    """Return integrated linear depth, taking each exact polygon centroid."""
    base = shapely.polygons(fine)
    target = shapely.polygons(coarse)
    tree = shapely.STRtree(base)
    left = shapely.area(base)
    right = shapely.area(target)
    coverage = np.zeros_like(left)
    area = np.zeros_like(right)
    prism = np.zeros_like(right)
    stretch = 0
    grad = np.linalg.solve(
        fine[:, 1:] - fine[:, :1], (levels[:, 1:] - levels[:, :1])[:, :, None]
    )[:, :, 0]
    for start in range(0, len(target), 1024):
        ids, old = tree.query(target[start : start + 1024], predicate="intersects")
        ids += start
        patches = shapely.intersection(base[old], target[ids])
        sizes = shapely.area(patches)
        wet = sizes > 0.0
        ids, old, sizes = ids[wet], old[wet], sizes[wet]
        middle = shapely.get_coordinates(shapely.centroid(patches[wet]))
        h = levels[old, 0] + np.einsum("ij,ij->i", middle - fine[old, 0], grad[old])
        assert np.all(np.isfinite(h)) and np.min(h) > 0.0
        np.add.at(coverage, old, sizes)
        np.add.at(area, ids, sizes)
        np.add.at(prism, ids, sizes * h)
        stretch += len(ids)
    audit = {
        "patches": stretch,
        "fine_max_abs_area_m2": max(abs(left - coverage)),
        "coarse_max_abs_area_m2": max(abs(right - area)),
        "relative_volume": abs(prism.sum() / (left @ levels.mean(axis=1)) - 1.0),
    }
    assert (
        audit["fine_max_abs_area_m2"] < 0.01 and audit["coarse_max_abs_area_m2"] < 0.01
    )
    assert audit["relative_volume"] < 1.0e-8 and np.min(prism) > 0.0
    return prism, audit


def synthetic():
    xy = np.array([[0.0, 0.0], [2.0, 0.0], [2.0, 3.0], [0.0, 3.0]])
    source = xy[[[0, 1, 2], [2, 3, 0]]]
    target = xy[[[3, 0, 1], [1, 2, 3]]]
    results = []
    for k in (np.array([0.0, 0.0]), np.array([0.4, -0.9])):
        expected = 3.0 * (5.0 + target.mean(axis=1) @ k)
        prism, report = integrate(source, target, 5.0 + source @ k)
        np.testing.assert_allclose(prism, expected, rtol=1.0e-12, atol=1.0e-12)
        results.append(report)
    return results


class Projected(pressure.NativeWave):
    def __init__(self, grid, openings, vector=None, **kwargs):
        super().__init__(grid, openings, **kwargs)
        if vector is not None:
            assert np.all(vector > 0.0) and len(vector) == len(self.index)
            speed = self.rate * self.depth ** (4.0 / 3.0)
            self.volume = vector.copy()
            self.depth = self.volume / self.area
            self.rate = speed / self.depth ** (4.0 / 3.0)
        assert np.all(np.isfinite(self.rate))


def vector(name):
    info = read("volume-" + name + ".json")
    assert info["identity"] == frozen("volume") and info["passing"]
    file = WORK / ("depth-" + name + ".npy")
    assert file.name == info["file"] and digest(file) == info["sha256"]
    return np.load(file, allow_pickle=False)


def project(name, full, other):
    # Only fully wet triangles can be removed. Partial and inactive stencils
    # must still have identical original vertices and physical area.
    f = full.c
    g = other.c
    deep_f = np.all(f.depth[full.tri] > 0.0, axis=1)
    deep_g = np.all(g.depth[other.tri] > 0.0, axis=1)
    edges0 = np.sort(f.fine_node[full.tri[~deep_f]], axis=1)
    edges1 = np.sort(g.fine_node[other.tri[~deep_g]], axis=1)
    assert np.array_equal(np.unique(edges0, axis=0), np.unique(edges1, axis=0))
    fine = full.xy[full.tri[deep_f]]
    coarse = other.xy[other.tri[deep_g]]
    levels = f.depth[full.tri[deep_f]]
    water, report = integrate(fine, coarse, levels)
    before = other.volume.copy()
    remap = before.copy()
    remap[deep_g] = water
    delta = (remap - before) / other.area
    details = {
        "fully_wet": int(deep_g.sum()),
        "active": len(deep_g),
        "area_error": abs(other.area.sum() / full.area.sum() - 1.0),
        "before_error": abs(before.sum() / full.volume.sum() - 1.0),
        "after_error": abs(remap.sum() / full.volume.sum() - 1.0),
        "native_prism_m3": float(before.sum()),
        "projected_prism_m3": float(remap.sum()),
        "depth_abs_change_m": np.quantile(abs(delta), [0.5, 0.9, 0.99, 1]).tolist(),
        "changed_cells": int((abs(delta) > 1.0e-6).sum()),
        "below_natural_spread": float(
            other.area[abs(delta) < 1.0].sum() / other.area.sum()
        ),
        "details": report,
    }
    assert details["after_error"] < 1.0e-8 and details["area_error"] < 1.0e-8
    dest = WORK / ("depth-" + name + ".npy")
    assert not dest.exists()
    np.save(dest, remap, allow_pickle=False)
    details.update(file=dest.name, sha256=digest(dest))
    return remap, details


def signature(name, values=None):
    grid, edges, report = active_mesh(name)
    result = {}
    records = {}
    rot, _ = modes.geodetic(grid, report["sites"])
    motion = Projected(grid, edges, values)
    assert all(modes.summarize(motion, report).values())
    for kind in ("tidal", "river"):
        if kind == "tidal":
            sol = motion.solve(tests.M2)
        else:
            # Water enters from the east. Disable eastern wave radiation
            # for the steady river diagnostic so all water leaves at sea.
            closed = Projected(grid, edges, values, closed=True)
            sol = closed.solve(0.0, 0.0, 1.0)
            assert abs(sol.reaction.sum() + 1.0) < 1.0e-7
        samples = [tests.probe(sol, report["sites"][s]) for s in modes.VALID]
        eta = np.stack([x for x, y in samples])
        uv = np.einsum("ij,ijk->ik", np.stack([y for x, y in samples]), rot)
        scale = eta[0] if kind == "tidal" else 1.0
        assert abs(scale) > 1.0e-6
        result[kind] = (eta / scale, uv / scale)
        records[kind] = {
            "budget": sol.budget,
            "normalizer": [float(np.real(scale)), float(np.imag(scale))],
        }
    return result, records


def distances(reference, actual):
    result = {}
    for kind, (level, speed) in actual.items():
        z, u = reference[kind]
        rows = {}
        for j, key in enumerate(modes.VALID):
            r = level[j]
            v = speed[j]
            row = {
                "stage_abs": abs(r),
                "stage_complex_error": abs(r - z[j]),
                "vector_magnitude": np.linalg.norm(v),
                "vector_complex_error": np.linalg.norm(v - u[j]),
                "u_re_im": [v[0].real, v[0].imag],
                "v_re_im": [v[1].real, v[1].imag],
            }
            for i, label in enumerate(("in_phase", "quadrature")):
                vector = v.real if i == 0 else v.imag
                baseline = u[j].real if i == 0 else u[j].imag
                if min(np.linalg.norm(vector), np.linalg.norm(baseline)) > 1.0e-14:
                    course = np.arctan2(vector[0], vector[1])
                    angle = np.arctan2(baseline[0], baseline[1])
                    row[label] = {
                        "course_deg": np.degrees(course) % 360.0,
                        "change_deg": (np.degrees(course - angle) + 180.0) % 360.0
                        - 180.0,
                    }
            rows[key] = row
        result[kind] = {
            "stations": rows,
            "mean_interior_stage_error": np.mean(
                [
                    rows[k]["stage_complex_error"]
                    for k in modes.VALID
                    if str(k).isdigit() and k != modes.VALID[0]
                ]
            ),
            "mean_meter_error": np.mean(
                [
                    rows[k]["vector_complex_error"]
                    for k in modes.VALID
                    if not str(k).isdigit()
                ]
            ),
        }
    return result


def compare():
    key = frozen("volume")
    assert not Path("projection.json").exists()
    synthetic_control = synthetic()
    reference, ref_budget = signature("full")
    entries = {
        "full": {"budget": ref_budget, "support": distances(reference, reference)}
    }
    full = pressure.NativeWave(*active_mesh("full")[:2])
    initial, old_budget = signature("original")
    entries["original"] = {
        "budget": old_budget,
        "support": distances(reference, initial),
    }
    for name in ("cavity", "sleeve"):
        slot = read("edges-" + name + ".json")
        if not all(v for k, v in slot["tests"].items() if k != "volume"):
            entries[name] = {"excluded": True, "checks": slot["tests"]}
            continue
        grid = pressure.NativeWave(*active_mesh(name)[:2])
        start = monotonic()
        projected, metrics = project(name, full, grid)
        elapsed = monotonic() - start
        before, budget = signature(name)
        after, new = signature(name, projected)
        report = {
            "secs": elapsed,
            "passing": True,
            "identity": key,
            **metrics,
            "prior": {"support": distances(reference, before), "budget": budget},
            "conservative": {"support": distances(reference, after), "budget": new},
        }
        entries[name] = {"passing": True, "full_record": "volume-" + name + ".json"}
        save("volume-" + name, report)
        print(
            name,
            elapsed,
            report["before_error"],
            report["after_error"],
            report["depth_abs_change_m"],
            flush=True,
        )
    save(
        "projection", {"identity": key, "analytic": synthetic_control, "grids": entries}
    )


if __name__ == "__main__":
    assert len(sys.argv) == 1
    compare()
