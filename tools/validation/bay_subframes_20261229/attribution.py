"""Forensic decomposition on two known discrepancy peaks. No fitting."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_plugins.fvcom.flux import edge_normals
from fdmr_plugins.fvcom.mesh import Coarse

from affine_split import push, shape_multiplier
from energy import edge_index, solve, templates
from hourly import port_flow
from smooth_graph import rotate
from subframe_data import WINDOW, N, case, digest, read, save, waves
from triangle_flux import Domain


def identity(z, meta):
    # Trace exactly the input and model elements used to build this history.
    work = Path(os.environ["FV"]) / "active.npz"
    record = json.loads((Path(os.environ["BAYMESH"]) / "mesh-audit.json").read_bytes())[
        "cases"
    ]["active"]
    assert digest(work) == record["cache_sha256"]
    mesh = Coarse.load(work)
    for tag in ("x", "y", "tri", "depth"):
        assert np.array_equal(getattr(z, tag), getattr(mesh, tag))
    receipt = json.loads(
        (Path(os.environ["PASSAGE"]) / "interfaces.json").read_bytes()
    )["history"]
    source = Path(os.environ["RESEARCH"]) / "input" / "extract.zip"
    assert digest(source) == receipt["source"]
    with ZipFile(source) as f:
        records = json.loads(f.read("ours-elements.json"))
    ports = []
    for ix, (position, at, side) in enumerate(meta["old_order"]):
        v = records[position]
        ports.append(
            {
                "contact": ix,
                "element": position,
                "channel": v["id"],
                "fraction": at,
                "upstream": v["up"],
                "downstream": v["down"],
                "side": side,
            }
        )
    for channel in ("442", "464", "528"):
        v = meta["routes"][channel]
        for j, end in enumerate(v["ends"]):
            assert len(ports) == end["index"]
            ports.append(
                {
                    "contact": end["index"],
                    "element": v["element"],
                    "channel": int(channel),
                    "restored": j,
                }
            )
    assert len(ports) == N
    return (
        mesh,
        ports,
        {
            "grid": record["cache_sha256"],
            "archive": receipt["source"],
            "elements": receipt["sha256"]["elements"],
        },
    )


def pulse(z, c, sample, triangle):
    i = np.searchsorted(c.rows, sample)
    assert c.rows[i] == sample
    level, ambient = waves.tide(c, i)
    h = z.depth + level
    normal = edge_normals(z, z.join.tolist())[:, 2:]
    residual = z.q[sample] - port_flow(z, normal, h[None, :], ambient[None, :, :])[0]
    tests = np.vstack((np.eye(N), -np.eye(N)[[0, 14, 30]]))
    rows = np.arange(len(tests))
    data = {
        j: {"u": np.zeros_like(h), "v": np.zeros_like(h), "level": level} for j in rows
    }
    solved = match_crossings(
        z, z.join.tolist(), z.sea.tolist(), z.cc, data, rows, rows, tests
    )
    assert np.array_equal(solved["seg"], z.owner)
    uv = np.array(
        [np.column_stack([solved["data"][j][k] for k in ("u", "v")]) for j in rows]
    ).astype(float)
    check = abs(uv[[0, 14, 30]] + uv[N:]).max()
    induced = uv[:N, triangle, :].mean(axis=1)
    test = ambient[triangle].mean(0) + residual @ induced
    stored = c.ref[i, triangle].astype(float).mean(axis=0)
    hh = h[triangle].mean()
    return (
        induced * hh,
        residual,
        hh,
        {
            "row": int(sample),
            "utc": datetime.fromtimestamp(int(z.t[sample]), UTC).isoformat(),
            "dry": int((h <= 0.0).sum()),
            "depth_m": float(hh),
            "antisymmetry": float(check),
            "rebuild": float(np.linalg.norm(test - stored)),
        },
    )


def detail(d, c, grid, state, ids, goal, step):
    z = d.z
    u, vertex, mid = state
    record = goal["peak"]["tide_minimum"]
    row = record["row"]
    triangle = record["cell"]["original_triangle"]
    ix = np.flatnonzero(d.orig == triangle)
    assert len(ix) == 1
    nodes = d.tri[ix]
    p = d.xy[nodes]
    v = (p - p.mean(axis=1)[:, None, :]) / d.width[ids[ix]].max()
    coeff, up, _, _ = shape_multiplier(v, u[ix], vertex[nodes], mid[ids[ix]])
    basis = push(up, rotate(coeff[:, 0, 1:3]))[0, :, 0, :].T
    a = WINDOW[0] + ((row - WINDOW[0]) // step) * step
    b = a + step
    fraction = (row - a) / step
    left, centre, right = [pulse(z, c, j, nodes[0]) for j in (a, row, b)]
    mean = (1.0 - fraction) * left[1] + fraction * right[1]
    delta = centre[1] - mean
    blend = (1.0 - fraction) * left[0] * left[1][:, None] + fraction * right[0] * right[
        1
    ][:, None]
    shift = (blend - centre[0] * mean[:, None]) / centre[2]
    missing = (basis - centre[0]) * delta[:, None] / centre[2]
    total = shift + missing

    def item(x):
        return {"xy": x.tolist(), "length": float(np.linalg.norm(x))}

    earlier = goal["methods"]["stats"]["tide_minimum"]["domain"]["max_ms"]
    gap = abs(np.linalg.norm(total.sum(axis=0)) - earlier)
    info = [x[-1] for x in (left, centre, right)]
    loc = record["cell"]["mesh_xy_m"]
    edges = d.xy[z.join]
    line = edges[:, 1] - edges[:, 0]
    t = np.einsum("ij,ij->i", loc - edges[:, 0], line) / (line**2).sum(axis=1)
    dist = np.linalg.norm(
        loc - edges[:, 0] - np.clip(t, 0.0, 1.0)[:, None] * line, axis=1
    )
    port_dist = np.full(N, np.inf)
    np.minimum.at(port_dist, z.owner, dist)
    order = np.argsort(-np.linalg.norm(total, axis=1))
    controls = max(max(x["antisymmetry"], x["rebuild"]) for x in info)
    report = {
        "times": info,
        "row": row,
        "triangle": triangle,
        "peak_ms": earlier,
        "error_ms": float(gap),
        "coordinates_deg": [
            float(grid.lon[nodes].mean()),
            float(grid.lat[nodes].mean()),
        ],
        "nearest": int(port_dist.argmin()),
        "dominant": int(order[0]),
        "motion": item(shift.sum(axis=0)),
        "interpolation": item(missing.sum(axis=0)),
        "sum": item(total.sum(axis=0)),
        "valid": bool(gap <= 1.0e-5 and controls <= 1.0e-6),
        "rates": [
            {
                "contact": int(i),
                "distance_m": float(port_dist[i]),
                "missing_m3s": float(delta[i]),
                "motion": item(shift[i]),
                "interpolation": item(missing[i]),
                "sum": item(total[i]),
            }
            for i in order
        ],
    }
    print(
        step,
        report["valid"],
        earlier,
        report["sum"],
        report["dominant"],
        report["coordinates_deg"],
        flush=True,
    )
    return report


def run():
    z, m, c = case("original")
    grid, ports, inputs = identity(z, m)
    d = Domain(z, c)
    ids = edge_index(d)
    cost, change, _ = templates(d, ids)
    state, _ = solve(d, ids, d.unit("geometry")[0], cost, change, 1)
    study = read("variational")["laws"]["energy"]
    return {
        "sources": inputs,
        "ports": ports,
        "witness": {
            str(step): detail(d, c, grid, state, ids, study[str(step)], step)
            for step in (4, 16)
        },
    }


if __name__ == "__main__":
    save("attribution", run())
