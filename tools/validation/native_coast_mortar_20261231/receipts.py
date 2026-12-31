"""Frozen paired forecast inputs for a two-sided finite-volume discharge study."""

import argparse
import sys
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path[:0] = [
    str(BASE / name)
    for name in (
        "delta_bay_reference_flux_20261231",
        "delta_bay_linear_depth_20261231",
        "delta_bay_coupling_20261231",
    )
]
from graph import WetGraph
from native import SCALARS, issued, require

from audit import Edition, day, epoch, read, sha, utc

WATER = {"u": "m/s", "v": "m/s", "level": "m"}
COAST_ID = "bc64e63609f5e2b291736cb3d842840a1a50f413ac3404c13b9274e8d5939c6a"


def parser():
    p = argparse.ArgumentParser()
    for name in ("first", "data", "geom", "extra", "rest", "output"):
        p.add_argument(name, type=lambda s: Path(s).resolve())
    p.add_argument("--limit", type=int)
    p.add_argument("--cycle", choices=("first", "second"))
    return p


def metadata(g, ed, info, index):
    g.inside = np.array([c == "1" for c in ed.geometry["bay"]["mouth"]["inside"]])
    require(
        g.inside.shape == (g.bay.count,)
        and np.any(g.inside)
        and not np.any(g.inside[g.join.owner]),
        "bad gate mask",
    )
    reaches = {q["id"]: q for q in index["reaches"]}
    cutoff = min(epoch(reaches[k]["extension_from"]) - 3600 for k in ("bay", "coast"))
    require(epoch(reaches["bay"]["source_native_through"]) == cutoff, "native support")
    g.nsource = g.clock <= cutoff
    g.cap = 1.01 * np.maximum(
        *[np.hypot(reach.state[:, 0], reach.state[:, 1]).max(1) for reach in (g.bay, g.coast)]
    )
    require(
        np.all(g.clock > info["published"])
        and np.all(np.diff(g.clock) == 3600)
        and len(g.clock) <= 336
        and g.nsource.any(),
        "unexpected time coverage",
    )
    g.info = {
        "issue": utc(info["issue"]),
        "available": utc(info["published"]),
        "first": utc(g.clock[0]),
        "last": utc(g.clock[-1]),
        "hours": len(g.clock),
        "native_hours": int(g.nsource.sum()),
        "native_through": utc(cutoff),
        "source": {k: reaches[k]["flow_source"] for k in ("bay", "coast")},
        "index_sha256": info["index"],
        "geometry_sha256": info["geometry"],
        "triangles": g.count,
        "shared": len(g.join.owner),
        "ocean": len(g.ocean.owner),
        "protected_inside": int(g.inside.sum()),
        "walls": g.bay.walls + g.coast.walls,
        "clocks_sha256": sha(g.clock.astype("<i8").tobytes()),
    }
    g.seal = signature(g)


def signature(g):
    return {
        reach.key: [sha(x.tobytes()) for x in (reach.state, reach.quality)]
        for reach in (g.bay, g.coast)
    }


def first(a):
    ed = Edition(a.first / "versions/ours")
    g = WetGraph(a.first)
    g.clock = g.case.clock
    info = {
        "issue": epoch(ed.index["cycle"]),
        "published": int(g.case.cutoff),
        "index": sha((ed.root / "index.json").read_bytes()),
        "geometry": sha((ed.root / "geometry/bay.json").read_bytes()),
    }
    metadata(g, ed, info, ed.index)
    return g


def archives(a, ed):
    # This validates the earlier receipts and connects to the matching 04:45 publication.
    paired, _ = issued(ed, a.data, a.geom, a.extra)
    info = read(a.data / "source.json")
    require(sha((a.rest / "source.json").read_bytes()) == COAST_ID, "unknown second receipt")
    files = {}
    for directory in (a.data, a.extra, a.rest):
        item = read(directory / "source.json")
        require(
            all(
                info[k] == item[k]
                for k in ("geometry", "issue", "published", "index", "source", "through")
            ),
            "mixed releases",
        )
        for name, record in item["files"].items():
            path = directory / name
            require(
                path.resolve() == path
                and path.is_relative_to(directory)
                and sha(path.read_bytes()) == record["sha256"]
                and record["mtime_ns"] <= info["published"] * 10**9,
                "modified source",
            )
            rel = ("bay/" if directory == a.data else "") + name
            require(rel not in files, "duplicate source")
            files[rel] = path
    geo = read(files["geometry/coast.json"])
    for key in ("lon", "lat", "x", "y", "depth_m", "triangles", "edges"):
        require(geo[key] == ed.geometry["coast"][key], "different shoreline or mesh")
    index = read(files["index.json"])
    require(sha(files["index.json"].read_bytes()) == info["index"], "wrong issue")
    return files, index, info, paired


def read_fields(files, reach, n, fields, times, kind=""):
    suffix = f".{kind}.fdf" if kind else ".fdf"
    title = f"{reach}:{kind}" if kind else reach
    values = {}
    for stamp in sorted({utc(t)[:10] for t in times}):
        raw = files[reach + "/" + stamp + suffix].read_bytes()
        spec = day(raw)
        require(
            spec.reach == title and spec.layers == 1 and spec.elements == n and spec.stride == 3600,
            "FDF layout",
        )
        for key, unit in fields.items():
            require(spec.column(key).unit == unit, "field unit")
        for j, t in enumerate(spec.times):
            if t not in times:
                continue
            require(t not in values and utc(t)[:10] == stamp, "duplicate or mislabeled clock")
            state = spec.frame(raw, j)
            values[t] = np.stack([state[k][0] for k in fields])
    require(np.array_equal(sorted(values), times), "missing hour")
    v = np.stack([values[t] for t in times]).astype(float)
    require(np.isfinite(v).all(), "nonfinite data")
    v.setflags(write=False)
    return v


def second(a):
    ed = Edition(a.first / "versions/ours")
    files, index, info, pair = archives(a, ed)
    g = WetGraph(a.first)
    # Keep only the already verified common geometric operators. No first-issue
    # discharge, levels, quality or inlet correction can enter the later run.
    del g.case, g.inflow
    t0 = (info["published"] // 3600 + 1) * 3600
    last = []
    for key in ("bay", "coast"):
        for suffix in (".fdf", ".quality.fdf"):
            raw = files[key + "/2027-01-14" + suffix].read_bytes()
            last.append(int(day(raw).times[-1]))
    g.clock = np.arange(t0, min(t0 + 335 * 3600, min(last)) + 1, 3600)
    for reach in (g.bay, g.coast):
        n = len(reach.xy)
        reach.state = read_fields(files, reach.key, n, WATER, g.clock)
        reach.quality = read_fields(files, reach.key, n, SCALARS, g.clock, "quality")
    metadata(g, ed, info, index)
    require(np.array_equal(g.clock[g.nsource], pair.clock), "04:45 clock mismatch")
    g.info["coastal_receipt_sha256"] = COAST_ID
    return g


def sources(a):
    for name, func in (("first", first), ("second", second)):
        if a.cycle is not None and name != a.cycle:
            continue
        g = func(a)
        print(name, g.info["first"], g.info["last"], len(g.clock), flush=True)
        yield name, g
        require(signature(g) == g.seal, "control modified")


if __name__ == "__main__":
    from audit import save

    args = parser().parse_args()
    save(args.output, {n: g.info | {"fields_sha256": g.seal} for n, g in sources(args)})
