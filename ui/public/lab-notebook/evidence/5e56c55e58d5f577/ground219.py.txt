"""Measured terrain and the archived 268 axis. No validation observations select routes."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from connection import WINDOW, nearest, path_length
from perimeter import OLD, landscape
from perimeter import ROOT as LOOP
from routes import trace
from scipy.ndimage import label
from scipy.spatial import cKDTree
from shapely import get_coordinates, line_interpolate_point
from terrain import UTM

ROOT = Path(__file__).resolve().parent


def connected(wet, a, b):
    lab, _ = label(wet)
    return bool(lab[tuple(a)] and lab[tuple(a)] == lab[tuple(b)])


def sill(depth, a, b):
    """Highest threshold allowing flow across shared faces, with no corner shortcuts."""
    if not connected(depth > 0.0, a, b):
        return None
    lo, hi = 0.0, min(depth[tuple(a)], depth[tuple(b)])
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        if connected(depth >= mid, a, b):
            lo = mid
        else:
            hi = mid
    return float(lo)


def load(inputs):
    x, y, z, _, pool, _, axes, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    sy, sx = WINDOW
    x = x[sx]
    y = y[sy]
    z = z[sy, sx].astype(float)
    assert np.all(np.diff(x) == 10) and np.all(np.diff(y) == -10)
    with ZipFile(inputs / "extract.zip") as file:
        g = json.loads(file.read("geometry.json"))
    ns = {n["id"]: UTM(n["lon"], n["lat"]) for n in g["nodes"] if n["id"] in (216, 219)}
    focus = next(n for n in g["elements"] if n["id"] == 268)
    assert (focus["up"], focus["down"]) == (216, 219)
    line = axes[268]
    if np.linalg.norm(np.subtract(line.coords[0], ns[216])) > 100:
        line = line.reverse()
    np.testing.assert_allclose(line.coords[0], ns[216], atol=1.0)
    np.testing.assert_allclose(line.coords[-1], ns[219], atol=1.0)
    coord = get_coordinates(
        line_interpolate_point(
            line, np.linspace(0, line.length, int(np.ceil(line.length / 5.0)) + 1)
        )
    )
    rc = np.rint(
        np.column_stack(((y[0] - coord[:, 1]) / 10.0, (coord[:, 0] - x[0]) / 10.0))
    ).astype(int)
    assert np.all(rc >= 0) and np.all(rc < np.array(z.shape))
    arms = {
        str(n): [e["id"] for e in g["elements"] if n in (e["up"], e["down"])]
        for n in ns
    }
    assert all(n in pool["nodes"] for n in ns)
    info = {
        "model": focus,
        "model_axis_m": float(line.length),
        "node_utm_m": ns,
        "adjacent_arms": arms,
        "pool_links": pool["nodes"],
        "axis_rc": rc.tolist(),
    }
    return x, y, z, mapped[sy, sx], info


def route(depth, a, b, mode):
    r, c = trace(depth, tuple(a), tuple(b), mode)
    return np.column_stack((r, c))


def inspect(inputs, work, out):
    x, y, z, mask, info = load(inputs)
    prior = json.loads((LOOP / "geometry.json").read_bytes())["path_rc"]
    entrance = np.array(prior["DA"])
    a = entrance[-1]
    d = entrance[0]
    raw = np.array(info["axis_rc"])

    def xy(p):
        return np.array([x[p[1]], y[p[0]]])

    results = {}
    footprints = {"mapped": mask, "terrain": np.ones_like(mask)}
    arrays = {"x": x, "y": y, "bed": z, "mapped": mask, "axis": raw, "D": d}
    for name, support in footprints.items():
        wet = np.where(support & (z < 0) & (z > -200.0), -z, 0.0)
        new, finish = [
            np.asarray(nearest(wet, x, y, info["node_utm_m"][k])) for k in (216, 219)
        ]
        r = results[name] = {
            "start_shift_m": float(np.linalg.norm(xy(a) - info["node_utm_m"][216])),
            "alt_shift_m": float(np.linalg.norm(xy(new) - info["node_utm_m"][216])),
            "end_shift_m": float(np.linalg.norm(xy(finish) - info["node_utm_m"][219])),
            "axis_wet_fraction": float(np.mean(wet[tuple(raw.T)] > 0)),
            "paths": {},
        }
        for start, p in (("meeting", a), ("anchor", new)):
            threshold = sill(wet, p, finish)
            r[start + "_limit_m"] = threshold
            if threshold is None:
                continue
            for mode in ("short", "deep"):
                path = route(
                    np.where(wet >= min(1.0, threshold), wet, 0.0), p, finish, mode
                )
                name2 = start + "_" + mode
                axis_distance = 10.0 * cKDTree(raw).query(path)[0]
                steps = np.r_[0.0, np.linalg.norm(np.diff(path, axis=0), axis=1) * 10.0]
                at = wet[tuple(path.T)]
                profile = {
                    "length_m": path_length(path),
                    "path_rc": path.tolist(),
                    "edge_margin_m": float(
                        10.0 * np.min(np.minimum(path, np.array(wet.shape) - 1 - path))
                    ),
                    "min_depth_m": float(at.min()),
                    "max_axis_gap_m": float(axis_distance.max()),
                    "fraction_away": float(
                        steps[axis_distance > info["model"]["width_m"] / 2].sum()
                        / steps.sum()
                    ),
                    "station_m": np.cumsum(steps).tolist(),
                    "depth_m": at.tolist(),
                    "D_gap_m": float(np.min(np.linalg.norm(path - d, axis=1)) * 10),
                }
                r["paths"][name2] = profile
                arrays[name + "_" + name2] = path
                print(
                    name,
                    name2,
                    round(threshold, 3),
                    [
                        round(profile[k], 3)
                        for k in (
                            "length_m",
                            "edge_margin_m",
                            "max_axis_gap_m",
                            "fraction_away",
                            "D_gap_m",
                        )
                    ],
                )
        print(name, {k: round(v, 3) for k, v in r.items() if k != "paths"})
    print(info["model"], info["model_axis_m"], info["adjacent_arms"])
    (out / "terrain.json").write_text(
        json.dumps({**info, "masks": results}, allow_nan=False, indent=1) + "\n"
    )
    np.savez(work / "ground.npz", **arrays)


if __name__ == "__main__":
    inspect(*map(Path, sys.argv[1:4]))
