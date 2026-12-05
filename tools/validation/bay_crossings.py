"""Replay an archived Bay day against its paired Delta issue in an empty output directory.

Example: python tools/validation/bay_crossings.py REGION BAY_WORK DELTA_ISSUE REGIONAL_ISSUE OUTPUT
             --at 2026-11-26T08:00:00+00:00 --node 1873 --coast-grid COAST_WORK/grid.npz

The archive must use the same verified coastal ownership geometry. For an
older, incomplete seam use its frozen historical source, not this repaired cut.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path

import fdmr_py
import numpy as np

from fdmr_plugins.fvcom import fields, flux, mesh
from fdmr_runner import bay


def read_day(file):
    _, _, n, _, steps, start, dt, series = fdmr_py.read_field_file(str(file))
    return {int(start + k * dt): {name: np.array(values[k*n:(k+1)*n]) for name, _, values in series}
            for k in range(steps)}


def parcel_speeds(geometry, file, instant, node):
    x, y = np.array(geometry["x"]), np.array(geometry["y"])
    tri = np.array(geometry["triangles"])
    edges = geometry["edges"]
    handoffs = [es for name, es in edges.items() if name != "open"]
    velocities = []
    for t in np.flatnonzero((tri == node).any(axis=1)):
        px, py = x[tri[t]].mean(), y[tri[t]].mean()
        engine = fdmr_py.MeshParcels(x.tolist(), y.tolist(), geometry["depth_m"], tri.ravel().tolist(),
                                     [n for e in edges["open"] for n in e],
                                     [n for es in handoffs for e in es for n in e],
                                     [i for i, es in enumerate(handoffs) for _ in es],
                                     float(instant), 2026, 0.0)
        engine.load_day(str(file))
        if not engine.add_parcel(px, py, float(instant), 0):
            raise ValueError(f"parcel rejected at triangle {t}")
        engine.step_to(float(instant) + 0.01)
        xx, yy, fate, *_ = engine.states()[0]
        velocities.append({"triangle": int(t), "fate": fate, "speed_m_s": math.hypot(xx-px, yy-py) / 0.01})
    return velocities


def crossing_budget(coarse, edges, points, data, times, q):
    normals = flux.edge_normals(coarse, edges)
    xy = np.column_stack((coarse.x, coarse.y))
    mid = xy[np.asarray(edges)].mean(axis=1)
    seg = np.linalg.norm(mid[:, None] - points, axis=2).argmin(axis=1)
    if len(np.unique(seg)) != len(points):
        raise ValueError("one or more crossings have no handoff edge")
    largest = 0.0
    for t, d in data.items():
        face = flux.edge_flux(coarse, normals, d["u"], d["v"], d["level"])
        target = np.array([np.interp(t, times, qq) for qq in q.T])
        largest = max(largest, float(np.abs(-np.bincount(seg, face) - target).max()))
    return largest


def replay(region, work, delta, publication, output, at, node, coast_grid):
    if at.tzinfo is None or at.minute or at.second or at.microsecond:
        raise ValueError("choose a whole hour and an explicit time zone")
    output.mkdir(parents=True, exist_ok=False)
    instant = int(at.timestamp())
    start = instant // 86_400 * 86_400
    end = start + 86_400
    name = datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%d.fdf")
    raw = {}
    for t in range(start, end, 3600):
        stamp = datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%dT%H00Z.npz")
        with np.load(work / "hours" / stamp) as f:
            raw[t] = {k: f[k] for k in ("u", "v", "level", "temperature", "salinity")}
    c = mesh.Coarse.load(work / "mesh.npz")
    cfg = bay.load(region)
    edges = mesh.classify(c, cfg["mesh"]["open_sea"], cfg["mesh"].get("handoffs", []))
    join = bay.join_of(delta, c, cfg["reach"], edges)
    edges = bay.add_cut_edges(c, edges, join, cfg.get("join", {}).get("cut_edges_m", 400.0))
    corrected, summary = bay.correct_outflow(c, edges, raw, delta, cfg["reach"])
    crossings = bay.crossings(join)
    points = np.array([[cut["x"], cut["y"]] for cut in crossings])
    td, q = bay.dsm2_cut_flows(delta, join)
    error = crossing_budget(c, edges[join["from"]], points, corrected, td, q)

    all_edges = mesh.boundary_edges(c.tri)
    normals = flux.edge_normals(c, all_edges)
    by_edge = {tuple(e): i for i, e in enumerate(all_edges)}
    ocean, ports = ([by_edge[tuple(sorted(e))] for e in edges[key]] for key in ("open", join["from"]))
    land = np.ones(len(all_edges), dtype=bool)
    land[ocean + ports] = False
    closure = land_leak = 0.0
    for t, d in corrected.items():
        du = d["u"].astype(float) - raw[t]["u"]
        dv = d["v"].astype(float) - raw[t]["v"]
        change = flux.edge_flux(c, normals, du, dv, d["level"])
        closure = max(closure, abs(float(change[ocean].sum() + change[ports].sum())))
        land_leak = max(land_leak, float(np.abs(change[land]).max(initial=0)))

    from fdmr_plugins.roms.grid import Grid
    cut, new_edges, data, _ = bay.cut_for_coast(c, edges, corrected, bay.coast_join(region), Grid.load(coast_grid))
    fields.write_days(data, cfg["reach"], output, start, end, depth=cut.depth)
    geo = mesh.geometry(cut, cfg["reach"], new_edges)
    original = json.loads((publication / "geometry" / f"{cfg['reach']}.json").read_text())
    if any(geo[k] != original[k] for k in ("x", "y", "triangles")):
        raise ValueError("archive and replay use different meshes")
    source_node = int(np.argmin(np.hypot(c.x - geo["x"][node], c.y - geo["y"][node])))
    old_file, new_file = publication / cfg["reach"] / name, output / name
    old, new = read_day(old_file), read_day(new_file)
    def speed(data, j):
        return float(np.hypot(data[instant]["u"][j], data[instant]["v"][j]))

    # Repeat the budget from the particle engine's rounded geometry and i16 day file.
    from fdmr_runner.coast import Plane
    published_mesh = Plane(geo["x"], geo["y"], geo["triangles"], geo["depth_m"])
    result = {"issue": publication.name, "delta_issue": delta.name, "time": at.isoformat(), "node": node,
              "source_node": source_node, "hours": len(raw), "crossings": len(points), "handoff_faces": len(ports),
              "raw_at_node_m_s": speed(raw, source_node), "old_at_node_m_s": speed(old, node),
              "new_at_node_m_s": speed(new, node),
              "max_source_m_s": max(float(np.hypot(d["u"], d["v"]).max()) for d in raw.values()),
              "max_corrected_m_s": max(float(np.hypot(d["u"], d["v"]).max()) for d in corrected.values()),
              "max_added_m_s": summary["largest_added_speed"], "max_crossing_error_m3_s": error,
              "max_packed_crossing_error_m3_s": crossing_budget(published_mesh, new_edges[join["from"]], points, new, td, q),
              "max_sea_join_imbalance_m3_s": closure, "max_land_face_added_flux_m3_s": land_leak,
              "old_particles": parcel_speeds(original, old_file, instant, node),
              "new_particles": parcel_speeds(geo, new_file, instant, node)}
    (output / "comparison.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("region", "work", "delta", "publication", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--at", type=datetime.fromisoformat, required=True)
    parser.add_argument("--node", type=int, required=True)
    parser.add_argument("--coast-grid", type=Path, required=True)
    print(json.dumps(replay(**vars(parser.parse_args())), indent=2))
