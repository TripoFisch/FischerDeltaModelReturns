"""Replay old contact assignments and build standalone geometry for transient tests."""

from __future__ import annotations

import io
import json
import os
from contextlib import chdir
from datetime import UTC, datetime
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

LAB = Path(os.environ["ST"]) / "lab"
OLD = Path(os.environ["BERMS"])
ARCHIVE = Path(os.environ["SOUTH"])
ROOT = Path(os.environ["ROOT"])
assert LAB.parent.name == "passage" and Path.cwd().name == "bay_passage_20261229"
ROUTES = ("442", "464", "528")
MESHES = ("original", "full", "sleeve")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def freeze(name):
    f = Path(name + ".sha256")
    for row in f.read_text().splitlines():
        sha, filename = row.split("  ", 1)
        assert Path(filename).name == filename and digest(filename) == sha, filename
    return digest(f)


def read(name):
    d = json.loads(Path(name + ".json").read_bytes())
    assert d["identity"] == freeze(name)
    return d


def save(name, d):
    with Path(name + ".json").open("x") as f:
        f.write(json.dumps(d, indent=2, allow_nan=False) + "\n")


def array(name, reference):
    p = LAB / (name + ".npz")
    assert digest(p) == reference
    with np.load(p, allow_pickle=False) as a:
        return {k: a[k] for k in a.files}


def keep(name, **data):
    p = LAB / (name + ".npz")
    with p.open("xb") as f:
        np.savez_compressed(f, **data)
    return digest(p)


def loader():
    with chdir(OLD), patch.dict(os.environ, {"ST": str(ARCHIVE)}):
        a = import_module("repair_mouths")
        source = import_module("read_gate_plot")
        report = {
            k: source.read(k)
            for k in ("chainage", "bridge", "launch", "intervals", "ownership")
        }
        for k, v in report.items():
            assert v["lock"] == source.lock(k)
        net, _, receipt, _ = a.geo.network()
        assert receipt == report["ownership"]["verification"]
        assert (
            tuple(str(k) for k in sorted(report["bridge"]["reciprocal_across_meshes"]))
            == ROUTES
        )
    return a, report, net, receipt


def flow_source(net, receipt):
    src = Path(os.environ["RESEARCH"]) / "input/extract.zip"
    assert digest(src) == receipt["input"]
    fields = ("t", "area", "flow_up", "flow_down")
    with ZipFile(src) as z:
        window = json.loads(z.read("window.json"))
        members = {f: z.read("ours-" + f + ".npy") for f in fields}
        members["elements"] = z.read("ours-elements.json")
        elements = json.loads(members["elements"])
    assert len(elements) == len(net["elements"])
    for m, e in zip(elements, net["elements"], strict=True):
        assert all(m[k] == e[k] for k in ("id", "up", "down", "start_m", "end_m"))
    data = {k: np.load(io.BytesIO(members[k]), allow_pickle=False) for k in fields}
    t = data["t"]
    date = [datetime.fromtimestamp(int(q), UTC) for q in (t.min(), t.max())]
    assert all(d.year == 2026 and d.month == 12 for d in date)
    assert np.all(np.diff(t) > 0)
    n = len(elements)
    for k in fields[1:]:
        assert data[k].shape == (len(t), n)
        data[k] = data[k].astype(float)
    note = {
        "source": receipt["input"],
        "metadata_window": window,
        "utc": [str(d) for d in date],
        "intervals": np.unique(np.diff(t)).tolist(),
        "count": len(t),
        "channels": n,
        "sha256": {k: sha256(v).hexdigest() for k, v in members.items()},
    }
    return data, note


def face(m, edge, pt, rounded=False):
    tri = m.tri
    xy = np.column_stack((m.x, m.y))
    depth = np.asarray(m.depth)
    if rounded:
        xy = np.round(xy, 1)
        depth = np.round(depth, 2)
    a, b = edge
    q = SimpleNamespace(tri=tri, x=xy[:, 0], y=xy[:, 1])
    norm = edge_normals(q, [edge])[0, 2:]
    width = np.linalg.norm(norm)
    norm = norm / width
    adj = np.flatnonzero((tri == a).any(1) & (tri == b).any(1))
    assert len(adj) == 1
    cell = tri[adj[0]]
    w = np.linalg.solve(np.vstack((xy[cell].T, np.ones(3))), np.r_[pt, 1.0])
    u, v = xy[a], xy[b]
    offset = float((u - pt) @ norm)
    height = np.maximum(0.0, 0.5 * (depth[a] + depth[b]))
    across = float((pt - u) @ (v - u) / width**2)
    return {
        "nodes": [int(a), int(b)],
        "cell": int(adj[0]),
        "opposite": int(next(x for x in cell if x not in [a, b])),
        "width": float(width),
        "depth": float(height),
        "section": float(height * width),
        "normal": norm.tolist(),
        "fraction": across,
        "setback": offset,
        "weights": w.tolist(),
        "inside": bool(min(w) > 0 and offset > 0 and 0 < across < 1),
        "wet": bool(min(depth[a], depth[b]) > 0),
    }


def pair_flows(data, i, pos):
    a, b = data["flow_up"][:, i], data["flow_down"][:, i]
    return np.column_stack([a * (1 - p) + b * p for p in pos])


def stats(u):
    mask = np.isfinite(u)
    v = u[mask]
    return {
        "valid": len(v),
        "min_p05_median_p95_max": np.quantile(v, [0, 0.05, 0.5, 0.95, 1.0]).tolist()
        if len(v)
        else [],
        "sign_changes": int(np.sum((u[1:] * u[:-1] < 0) & mask[1:] & mask[:-1])),
    }


def continuity(data, e, r):
    f = r["fractions"]
    flow = pair_flows(data, e, f)
    t = data["t"]
    area = data["area"][:, e]
    timesteps = np.diff(t)
    rate = flow[:, 0] - flow[:, 1]
    volume = area * r["transport_m"]
    into = 0.5 * (rate[1:] + rate[:-1]) * timesteps
    absolute = np.sum(abs(flow), axis=1)
    total = 0.5 * (absolute[1:] + absolute[:-1]) * timesteps
    residual = np.diff(volume) - into
    valid = np.isfinite(area) & (area > 0.0) & np.isfinite(flow).all(1)
    ok = valid[1:] & valid[:-1] & (timesteps == np.median(timesteps))
    sec = np.where(valid, area, np.nan)
    absolute_flux = float(sum(total[ok]))
    return {
        "area": stats(area),
        "flow": [stats(q) for q in flow.T],
        "speed": [stats(q / sec) for q in flow.T],
        "eligible": int(ok.sum()),
        "missing_area_or_flow": int((~valid).sum()),
        "absolute_endpoint_m3": absolute_flux,
        "implied_m3": float(sum(into[ok])),
        "storage_m3": float(sum(np.diff(volume)[ok])),
        "signed_difference_m3": float(sum(residual[ok])),
        "absolute_difference_fraction": float(sum(abs(residual[ok])) / absolute_flux)
        if absolute_flux > 0
        else None,
    }


def prepare(a, r, net, data, name):
    with chdir(OLD), patch.dict(os.environ, {"ST": str(ARCHIVE)}):
        model = a.geo.joint(name, net)
        state = a.faces.boundary(model)
        old = a.bv.claims(model["serialized"]["edges"], model["spec"], state)
        ids = r["bridge"]["chosen"]
        options = a.ports(model, net, state, r["intervals"]["cases"][name], ids)
        assert options == r["launch"]["meshes"][name]["placements"]
        edge_index = {v: i for i, v in enumerate(state["edges"])}
        check = a.test(model, state, old, edge_index, ROUTES, options, "axis")
        assert check == r["launch"]["meshes"][name]["trials"][",".join(ROUTES)]["axis"]
        assert check["failure"] is None and check["supplement_matches"]
    m = model["grid"]
    edges = model["serialized"]["edges"]
    posts = model["cuts"]
    old_edges = np.array(edges["delta"], int)
    boundary = a.geo.mesh.boundary_edges(m.tri)
    new_edges = []
    centres = [[c["x"], c["y"]] for c in posts]
    q = []
    for c in posts:
        pair = pair_flows(data, c["element"], [c["at"]])[:, 0]
        q.append(pair if c["inside"] == "down" else -pair)
    pathways = {}
    for k in ROUTES:
        i = ids[k]
        assert int(k) == net["elements"][i]["id"]
        length = r["chainage"]["grids"][name]["bridges"][k]["cases"]["projected"]
        model_q = pair_flows(data, i, length["fractions"])
        path = pathways[k] = {
            "element": i,
            "chain": length,
            "ends": [],
            "hydraulics": continuity(data, i, length),
        }
        for j, item in enumerate(options[k]):
            assert j == item["end"]
            faceid = item["face"]
            edge = boundary[faceid]
            point = item["launch"]["axis"]
            assert point["supported"]
            pt = np.array([point["x"], point["y"]])
            ends = {
                "face": int(faceid),
                "index": len(centres),
                "point": pt.tolist(),
                "mesh": face(m, edge, pt),
                "stored": face(m, edge, pt, True),
            }
            centres.append(pt.tolist())
            new_edges.append(edge)
            path["ends"].append(ends)
            q.append((-1 if j == 0 else 1) * model_q[:, j])
    added = np.asarray(new_edges)
    join = np.vstack((old_edges, added))
    crossing = np.asarray(centres)
    mid = np.column_stack((m.x, m.y))[join].mean(1)
    nearest = np.argmin(
        np.linalg.norm(mid[:, None] - crossing[None, :, :], axis=2), axis=1
    )
    assert np.array_equal(nearest[-6:], np.arange(len(posts), len(posts) + 6))
    available = sorted(set(range(len(centres))) - set(nearest.tolist()))
    q = np.column_stack(q)
    assert len(np.unique(np.sort(join, axis=1), axis=0)) == len(join)
    record = {
        "n": len(m.x),
        "baseline": len(posts),
        "baseline_edges": len(old_edges),
        "unchanged": check,
        "without_edge": available,
        "unassigned_nonzero": [j for j in available if np.any(q[:, j] != 0)],
        "routes": pathways,
        "old_order": [[c["element"], c["at"], c["inside"]] for c in posts],
    }
    record["private"] = keep(
        "interface_" + name,
        x=m.x,
        y=m.y,
        tri=m.tri,
        depth=m.depth,
        join=join,
        sea=np.asarray(edges["open"]),
        cc=crossing,
        owner=nearest,
        q=q,
        t=data["t"],
    )
    return record


def main():
    identity = freeze("interfaces")
    a, report, net, receipt = loader()
    data, history = flow_source(net, receipt)
    result = {"identity": identity, "history": history, "meshes": {}}
    for name in MESHES:
        z = prepare(a, report, net, data, name)
        result["meshes"][name] = z
        print(
            name,
            z["n"],
            z["baseline"],
            z["without_edge"],
            [
                (k, [e["stored"]["inside"] for e in row["ends"]])
                for k, row in z["routes"].items()
            ],
            flush=True,
        )
    save("interfaces", result)


if __name__ == "__main__":
    main()
