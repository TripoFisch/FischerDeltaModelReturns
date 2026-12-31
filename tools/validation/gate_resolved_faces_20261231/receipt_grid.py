"""Read only the specified Bay issue, public forecast files and original mesh."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import h5py
import numpy as np
from acquire import CAP, FIRST, ORIGIN, PROPERTIES, SUPPORT, digest, ensure, name, read
from audit import save, utc
from fdmr_plugins.fvcom import fields, layout, mesh
from native import issued_inputs
from receipts import Edition


def parser():
    p = argparse.ArgumentParser()
    for k in ("first", "data", "geom", "raw", "out"):
        p.add_argument(k, type=lambda x: Path(x).resolve())
    return p


def origin(a):
    ed = Edition(a.first / "versions/ours")
    meta, key = issued_inputs(a.data, a.geom, ed)
    h = a.raw / name(FIRST)
    raw, offset = read(a.raw, FIRST)
    ensure(
        not offset
        and digest(raw) == "6a40bac35ac68ae40c54b6f21bc18f9d3eb2b8d73be1fbc6dda82e0fea4edcc9",
        "different public source",
    )
    with h5py.File(h) as dataset:
        ensure(
            dataset.attrs["title"] == b"SFBOFS" and dataset.attrs["source"] == b"FVCOM_4.4.7",
            "wrong source",
        )
        for field, kind, units in (
            ("u", b"Eastward Water Velocity", b"meters s-1"),
            ("v", b"Northward Water Velocity", b"meters s-1"),
            ("zeta", b"Water Surface Elevation", b"meters"),
        ):
            ensure(
                dataset[field].attrs["long_name"] == kind
                and dataset[field].attrs["units"] == units,
                "unverified velocity axis or datum",
            )
        ensure(
            dataset["time"].attrs["units"] == b"seconds since 2013-01-01 00:00:00", "unknown clock"
        )
        widths = -dataset["siglev"][:, 0].astype(float)
    fine = mesh.read_fine(h)
    c = mesh.Coarse.load(a.geom / "mesh.npz")
    raw_nodes = c.fine_node[key]
    ensure(
        np.array_equal(fine.tri, c.el_nodes)
        and np.array_equal(fine.x[c.fine_node], c.x)
        and np.array_equal(fine.y[c.fine_node], c.y)
        and np.array_equal(fine.depth[c.fine_node], c.node_depth)
        and np.allclose(mesh.node_mean(c, fine.depth), c.depth, atol=1e-10, rtol=0),
        "incompatible source and mesh",
    )
    coarse = SimpleNamespace(
        xy=np.column_stack((c.x[key], c.y[key])),
        tri=ed.grid.tri,
        depth=c.depth[key],
        inside=np.array([k == "1" for k in ed.geometry["bay"]["mouth"]["inside"]]),
        raw_nodes=raw_nodes,
        lon=fine.lon[raw_nodes],
        lat=fine.lat[raw_nodes],
    )
    ensure(coarse.inside.shape == (len(coarse.tri),), "missing gate")
    sigma = fields.sigma_interfaces(h)
    ensure(
        len(sigma) == 21 and np.all(np.diff(sigma) > 0) and np.max(abs(sigma - widths)) < 1e-6,
        "nonuniform sigma metadata",
    )
    triangle = SimpleNamespace(xy=np.column_stack((fine.x, fine.y)), tri=fine.tri, bed=fine.depth)
    return SimpleNamespace(
        original=c,
        mesh=coarse,
        idx=key,
        fine=triangle,
        meta=meta,
        layout=layout.read_layout(h),
        wet=layout.read_layout(h, names=("wet_nodes", "wet_cells")),
        sigma=np.diff(sigma),
        unrounded=widths,
    )


def step(a, g, k):
    raw, offset = read(a.raw, k)
    leads = (
        ("time", "zeta", "u", "v", "temp", "salinity")
        if k in PROPERTIES
        else ("time", "zeta", "u", "v")
    )
    if k != FIRST:
        ensure(g.layout.span(leads) == (offset, offset + len(raw)), "wrong layout")
        wet, first = read(a.raw, k, True)
        ensure(g.wet.span(g.wet.vars.keys()) == (first, first + len(wet)), "wrong wet mask")
    else:
        wet, first = raw, offset

    def arrays(q, data, start, names):
        return [q.decode(s, data, start)[0] for s in names]

    nodes, cells = arrays(g.wet, wet, first, ("wet_nodes", "wet_cells"))
    ensure(np.all(np.isin(nodes, (0, 1))) and np.all(np.isin(cells, (0, 1))), "unknown mask")
    cycle = int(datetime(2026, 12, 31, 3, tzinfo=UTC).timestamp())
    stamp = cycle + int(k) * 3600
    ensure(stamp > g.meta["published"], "history")
    recorded, coarsened = fields.hour(g.layout, raw, offset, g.original, quality=k in PROPERTIES)
    ensure(recorded == stamp, "forecast clock")
    filename = utc(stamp).replace("-", "").replace(":", "")[:13] + "Z.npz"
    ensure(filename in g.meta["files"], "unpaired forecast")
    with np.load(a.data / filename, allow_pickle=False) as source:
        for key, x in coarsened.items():
            ensure(np.isfinite(x).all() and np.array_equal(x, source[key]), "remap mismatch " + key)
    z, u, v = arrays(g.layout, raw, offset, ("zeta", "u", "v"))
    ensure(
        u.shape == v.shape == (20, len(g.fine.tri)) and z.shape == (len(g.fine.xy),),
        "shape mismatch",
    )
    extra = {}
    if k in PROPERTIES:
        extra = dict(
            zip(
                ("temperature", "salinity"),
                arrays(g.layout, raw, offset, ("temp", "salinity")),
                strict=True,
            )
        )
    for x in (z, u, v, *extra.values()):
        ensure(np.isfinite(x).all(), "incomplete field")
    ensure(
        np.max(abs(u)) < 50 and np.max(abs(v)) < 50 and np.max(abs(z)) < 50, "invalid water scale"
    )
    return SimpleNamespace(
        nodes=nodes.astype(bool),
        cells=cells.astype(bool),
        time=stamp,
        level=z.astype(float),
        u=u,
        v=v,
        coarsened={k: x[g.idx].astype(float) for k, x in coarsened.items()},
        quality=extra,
        lead=k,
    )


def verify(a, g):
    receipt = json.loads((a.raw / "acquisition.json").read_bytes())
    ensure(receipt["charged"] <= CAP, "acquisition budget")
    entries = receipt["entries"]
    fixed = {str(k) + suffix for k in SUPPORT for suffix in (("", "-wet") if k != FIRST else ("",))}
    ensure(set(entries) == fixed, "unsupported source coverage")
    for name_id, item in entries.items():
        ensure(item["url"] == ORIGIN + name(int(name_id.split("-")[0])), "wrong public source")
    total = sum(item["bytes"] for item in entries.values())
    ensure(total <= receipt["charged"], "byte counter")
    records = []
    for k in SUPPORT:
        s = step(a, g, k)
        records.append(
            {
                "time": utc(s.time),
                "lead": k,
                "dry_nodes": int((~s.nodes).sum()),
                "dry_cells": int((~s.cells).sum()),
                "matched": sorted(s.coarsened),
                "wet_depth_min_m": float(np.min(g.fine.bed[s.nodes] + s.level[s.nodes])),
            }
        )
    return {
        "index": g.meta["index"],
        "source": g.meta["source"],
        "availability": utc(g.meta["published"]),
        "raw_nodes": len(g.fine.xy),
        "raw_triangles": len(g.fine.tri),
        "retained": len(g.mesh.xy),
        "retained_cells": len(g.mesh.tri),
        "layers": len(g.sigma),
        "interface_roundoff": float(abs(g.unrounded - np.arange(21) / 20).max()),
        "unequal_width_max": float(abs(g.sigma - 1 / len(g.sigma)).max()),
        "archive_bytes": total,
        "records": records,
        "public_objects": {
            key: {k: row[k] for k in ("url", "bytes", "sha256", "start")}
            for key, row in entries.items()
        },
    }


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    save(args.out, verify(args, data))
