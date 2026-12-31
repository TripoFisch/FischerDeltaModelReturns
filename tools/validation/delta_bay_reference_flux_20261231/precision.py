"""Factorial isolation of the effect of mesh precision on the actual normal velocities."""

import argparse
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from face import candidates
from native import edge_normals, issued, issued_inputs, reference, require, sha, utc
from trial import inspect

from audit import save

MESH_HASH = "2b1a85e4d5fc3963268c90395bd6a7ae5a9e087c7134026bdaffa2b3ef4749ad"


def precision_mesh(original, mesh, order):
    """Require the original pre-issue source, same selection, projection and depth."""
    require(sha(mesh.read_bytes()) == MESH_HASH, "unexpected source mesh")
    require(mesh.stat().st_mtime_ns < 1798680000 * 10**9, "verify pre-issue mesh date")
    with np.load(mesh, allow_pickle=False) as z:
        x, y, d = [z[k][order] for k in ("x", "y", "depth")]
    require(np.max(np.hypot(x - original.x, y - original.y)) < 0.071, "projection change")
    require(np.max(abs(d - original.depth)) <= 0.00501, "depth change")
    return SimpleNamespace(x=x, y=y, depth=d, tri=original.tri, edges=original.edges)


def orient(case, old, new, coords=True, bed=True):
    a = edge_normals(old, old.edges["delta"])
    b = edge_normals(new, new.edges["delta"]) if coords else a
    i, j = a[:, :2].astype(int).T
    nx, ny = (-a[:, 2:] / case.length[:, None]).T
    length = np.linalg.norm(b[:, 2:], axis=1)
    xx, yy = (-b[:, 2:] / length[:, None]).T
    cosine = nx * xx + ny * yy
    sine = ny * xx - nx * yy
    require(np.all(cosine > 0) and np.all(abs(cosine**2 + sine**2 - 1) < 1e-13), "flipped edge")
    u = case.normal * cosine[:, None] + case.tangent * sine[:, None]
    v = case.tangent * cosine[:, None] - case.normal * sine[:, None]
    require(
        np.max(abs(np.hypot(u, v) - np.hypot(case.normal, case.tangent))) < 1.0e-12, "speed changed"
    )
    h = case.depth.copy()
    if bed:
        h += (new.depth - old.depth)[np.stack((i, j), 1)]
    return replace(case, normal=u, tangent=v, depth=h, length=length).lock()


def selected(source, pair, geometry, delta, mesh):
    ed, c = reference(source)
    a, b = issued(ed, pair, geometry, delta)
    _, matching = issued_inputs(pair, geometry, ed)
    actual = precision_mesh(ed.grid, mesh, matching)
    return ed.grid, actual, c.lock(), a.lock(), b.lock()


def main(source, pair, geometry, delta, mesh):
    old, new, c, a, b = selected(source, pair, geometry, delta, mesh)
    records = {}
    for name, case in (("primary", c), ("later", a), ("raw", b)):
        group = {}
        for kind in ("published", "bed", "xy", "full", "raw_level"):
            if kind == "raw_level" and name != "later":
                continue
            current = (
                case if kind == "published" else orient(case, old, new, kind != "bed", kind != "xy")
            )
            if kind == "raw_level":
                current = replace(current, depth=orient(b, old, new).depth).lock()
            rows = {}
            for op in candidates(current):
                if op.name not in ("control", "reciprocal"):
                    continue
                r = inspect(current, op)
                notes = []
                for i, k in np.argwhere(op.rejected)[:5]:
                    notes.append(
                        {
                            "channel": current.labels[k],
                            "utc": utc(current.clock[i]),
                            "normal": current.normal[i, current.ids == k].tolist(),
                            "target_m3_s": float(current.target[i, k]),
                        }
                    )
                rows[op.name] = {
                    k: r[k]
                    for k in (
                        "net",
                        "midpoint_net",
                        "unserved",
                        "wrong_way",
                        "scalar_shape_pass",
                        "max_speed_ratio",
                        "energy_ratio",
                        "failed_mouth_hours",
                        "face_pass",
                    )
                }
                rows[op.name]["unsupported"] = notes
            rows["maximum_reprojection_m_s"] = float(abs(current.normal - case.normal).max())
            group[kind] = rows
            print(
                name,
                kind,
                rows["control"]["net"]["rms"],
                rows["control"]["midpoint_net"]["rms"],
                rows["reciprocal"]["face_pass"],
                rows["reciprocal"]["unserved"],
                flush=True,
            )
        records[name] = group
    return records


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("source", "pair", "geometry", "delta", "mesh", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    save(a.output, main(a.source, a.pair, a.geometry, a.delta, a.mesh))
