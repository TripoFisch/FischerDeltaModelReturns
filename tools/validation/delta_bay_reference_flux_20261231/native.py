"""Restricted read-only inputs for the reference transfer tests."""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "delta_bay_coupling_20261231"))
from fdmr_plugins.fvcom.flux import edge_normals

from audit import day, epoch, read, require, sha, shared_inputs, subset, utc, windows

SCALARS = {"salinity": "psu", "temperature": "degC"}
QUALITY = {**SCALARS, "salinity_source": "psu", "temperature_source": "degC"}


@dataclass
class Mouths:
    name: str
    clock: np.ndarray
    cutoff: int
    end: int
    labels: list
    ids: np.ndarray
    length: np.ndarray
    normal: np.ndarray
    tangent: np.ndarray
    depth: np.ndarray
    target: np.ndarray
    quality: np.ndarray | None
    source: np.ndarray | None
    delta: np.ndarray | None

    def fields(self):
        return [i for i in vars(self).values() if isinstance(i, np.ndarray)]

    def seal(self):
        return [(v.shape, v.dtype.str, sha(v.tobytes())) for v in self.fields()]

    def validate(self):
        n = len(self.clock)
        k = len(self.labels)
        e = len(self.length)
        shape = (n, e, 2)
        require(
            n and self.clock[0] > self.cutoff and np.all(np.diff(self.clock) == 3600), "bad clocks"
        )
        require(k >= 1 and len(set(self.labels)) == k, "ambiguous channel")
        require(
            self.ids.shape == (e,) and np.array_equal(np.unique(self.ids), np.arange(k)),
            "bad ownership",
        )
        require(self.target.shape == (n, k), "missing target")
        require(self.normal.shape == self.tangent.shape == self.depth.shape == shape, "shape")
        require(np.all(self.length > 0) and np.all(self.depth > 0), "dry or degenerate")
        for x in self.fields():
            require(np.isfinite(x).all(), "nonfinite data")
        for a in (self.quality, self.source):
            require(a is None or a.shape == shape + (2,), "incorrect scalar layout")
        require(self.delta is None or self.delta.shape == (n, k, 2), "incomplete scalar donor")

    def lock(self):
        self.validate()
        for v in self.fields():
            v.setflags(write=False)
        return self

    def manifest(self):
        return {
            "name": self.name,
            "start": utc(self.clock[0]),
            "end": utc(self.clock[-1]),
            "available": utc(self.cutoff),
            "hours": len(self.clock),
            "native_through": utc(self.end),
            "native_hours": int(np.sum(self.clock <= self.end)),
            "channels": self.labels,
            "faces": len(self.ids),
            "min_depth": float(self.depth.min()),
            "max_depth": float(self.depth.max()),
            "bay_scalars": self.quality is not None,
            "source_scalars": self.source is not None,
            "delta_scalars": self.delta is not None,
            "sha256_of_normalized_fields": sha(json.dumps(self.seal()).encode()),
        }


def build(name, ed, t, cutoff, end, flow, target, quality=None, source=None, delta=None):
    en = edge_normals(ed.grid, ed.grid.edges["delta"])
    nodes = en[:, :2].astype(int)
    length = np.linalg.norm(en[:, 2:], axis=1)
    nx, ny = (-en[:, 2:] / length[:, None]).T
    vx, vy = flow[:, 0, nodes], flow[:, 1, nodes]
    h = ed.grid.depth[nodes] + flow[:, 2, nodes]
    normal = nx[:, None] * vx + ny[:, None] * vy
    tangent = ny[:, None] * vx - nx[:, None] * vy

    def scalar(x):
        return None if x is None else np.moveaxis(x[:, :, nodes], 1, -1)

    return Mouths(
        name,
        t,
        cutoff,
        end,
        list(ed.ids),
        ed.seg.copy(),
        length,
        normal,
        tangent,
        h,
        target,
        scalar(quality),
        scalar(source),
        delta,
    )


def reference(root):
    ed, _, clocks, _, ref, _, full, h, b, _ = shared_inputs(root)
    cutoff = max(clocks.values())
    choose = windows(full, cutoff)["forecast"]
    times = full[choose]
    require(
        len(times) == 336 and utc(clocks["issue"]) == "2026-12-31T01:15:00Z", "unexpected issue"
    )

    def read_quality(key, names):
        dates, values = ed.series(key, names, "quality")
        support, _, ix = subset(times, dates)
        require(np.array_equal(support, times), "missing quality date")
        return values[ix, :, 0].astype(float)

    quality = read_quality("bay", QUALITY)
    delta = read_quality("delta", SCALARS)
    ids = [c["element"] for c in ed.cuts]
    donor = np.moveaxis(delta[:, :, ids], 1, -1)
    end = epoch(ed.reaches["bay"]["source_native_through"])
    return ed, build(
        "reference",
        ed,
        times,
        cutoff,
        end,
        b[choose].astype(float),
        ref[h[choose]],
        quality[:, :2],
        quality[:, 2:],
        donor,
    )


def issued_inputs(data, mesh, ed):
    """Strict identity chain of the earlier 04:45 archive. No station histories."""
    inputs = []
    for folder, expected in (
        (data, "433b9f14241f71a37a2f0cd457131ffb0dc123dbb6b42a31770260d1fcb246a4"),
        (mesh, "159261c7c461798fac15859161d4e2ad6bff602aeb0a7e34a149bd2651258410"),
    ):
        source = (folder / "source.json").read_bytes()
        require(sha(source) == expected, "unknown archive")
        meta = json.loads(source)
        for name, item in meta["files"].items():
            f = folder / name
            require(
                f.parent == folder
                and not f.is_symlink()
                and sha(f.read_bytes()) == item["sha256"]
                and item["mtime_ns"] <= meta["published"] * 10**9,
                "archive changed",
            )
        inputs.append(meta)
    a, b = inputs
    require(
        a["index"] == b["index"]
        and a["geometry"] == b["files"]["bay.json"]["sha256"]
        and a["published"] == b["published"]
        and a["issue"] == b["issue"]
        and a["source"] == "noaa-ofs:sfbofs cycle 20261231T0300Z",
        "different issues",
    )
    geom = read(mesh / "bay.json")
    for key in ("lon", "lat", "x", "y", "depth_m", "triangles", "edges", "mouth"):
        require(geom[key] == ed.geometry["bay"][key], "different physical topology")
    with np.load(mesh / "mesh.npz", allow_pickle=False) as raw:
        points = np.column_stack((geom["x"], geom["y"]))
        dist, idx = cKDTree(np.column_stack((raw["x"], raw["y"]))).query(points, k=2)
        key = idx[:, 0]
        require(
            np.max(dist[:, 0]) < 0.071
            and np.min(dist[:, 1]) > 0.071
            and len(np.unique(key)) == len(key),
            "ambiguous coastal cut",
        )
        for k, n, tol in (
            ("lon", "lon", 5.01e-6),
            ("lat", "lat", 5.01e-6),
            ("depth", "depth_m", 0.00501),
        ):
            require(np.max(abs(raw[k][key] - geom[n])) <= tol, "coordinate or depth mismatch")
        topology = {tuple(sorted(i)) for i in raw["tri"]}
        require(all(tuple(sorted(i)) in topology for i in key[ed.grid.tri]), "missing triangle")
    return a, key


def issued(base, data, mesh, extra):
    """Rejoin the later sensor-independent actual release. No target transferred from base."""
    from copy import copy

    from audit import crossings, segments

    info, nodes = issued_inputs(data, mesh, base)
    receipt = (extra / "source.json").read_bytes()
    require(
        sha(receipt) == "e289f4169cc3cb160e91a7fe9c37dc419abd89d2aac428eaefe0af1317fa1a15",
        "changed Delta archive",
    )
    manifest = json.loads(receipt)
    require(
        all(
            manifest[k] == info[k]
            for k in ("geometry", "index", "issue", "published", "source", "through")
        ),
        "Delta and Bay are not paired",
    )
    for path, record in manifest["files"].items():
        file = extra / path
        require(
            file.resolve() == file
            and file.is_relative_to(extra)
            and sha(file.read_bytes()) == record["sha256"]
            and record["mtime_ns"] <= info["published"] * 10**9,
            "changed Delta file",
        )
    index = read(extra / "index.json")
    require(
        sha((extra / "index.json").read_bytes()) == info["index"]
        and index["version"] == "ours"
        and epoch(index["cycle"]) == info["issue"]
        and epoch(index["created"]) <= info["published"],
        "issue identity",
    )
    reaches = {x["id"]: x for x in index["reaches"]}
    require(
        reaches["bay"]["flow_source"] == info["source"]
        and reaches["bay"]["source_native_through"] == info["through"],
        "source mismatch",
    )
    (boundary,) = [e for e in index["handoffs"] if (e["from"], e["to"]) == ("delta", "bay")]
    require(not boundary["unsupported"], "unsupported crossing")
    flow = read(extra / "geometry/delta.json")["elements"]
    ref = copy(base)
    ref.cuts = cuts = crossings(boundary)
    ref.ids = [flow[c["element"]]["id"] for c in cuts]
    ref.seg = segments(ref.grid, cuts)
    require(
        set(ref.ids) == set(base.ids)
        and all(ref.ids[i] == base.ids[j] for i, j in zip(ref.seg, base.seg, strict=True)),
        "unsupported physical correspondence",
    )
    start = info["published"]
    stop = epoch(info["through"])
    clocks = np.arange((1 + start // 3600) * 3600, stop + 1, 3600)
    recorded = {}
    for filename in sorted(info["files"]):
        if not filename.endswith(".fdf"):
            continue
        raw = (data / filename).read_bytes()
        spec = day(raw)
        require(
            spec.reach == "bay" and spec.elements == len(nodes) and spec.stride == 3600,
            "bad Bay FDF",
        )
        for j, t in enumerate(spec.times):
            if t not in clocks:
                continue
            stamp = utc(t).replace("-", "").replace(":", "")[:13] + "Z.npz"
            require(
                stamp in info["files"] and t not in recorded,
                "missing, duplicate or unverified issue",
            )
            frame = spec.frame(raw, j)
            original = np.array([frame[k][0] for k in ("u", "v", "level")], float)
            with np.load(data / stamp, allow_pickle=False) as source:
                prior = np.array([source[k][nodes] for k in ("u", "v", "level")], float)
                quality = np.array([source[k][nodes] for k in SCALARS], float)
            require(
                np.isfinite(prior).all()
                and np.max(abs(original[2] - prior[2]))
                <= 0.5 * abs(spec.column("level").scale) + 1e-6,
                "source water level differs",
            )
            recorded[t] = (original, prior, quality)
    require(np.array_equal(sorted(recorded), clocks), "missing native hours")
    bay, noaa, raw_sensors = [
        np.stack(rows) for rows in zip(*(recorded[t] for t in clocks), strict=True)
    ]

    def fields(reach, keys):
        times = {}
        for filename in sorted(manifest["files"]):
            if not filename.endswith(".fdf"):
                continue
            raw = (extra / filename).read_bytes()
            spec = day(raw)
            if spec.reach != reach:
                continue
            for name, unit in keys.items():
                require(spec.column(name).unit == unit, "unknown field unit")
            for j, t in enumerate(spec.times):
                if t not in clocks:
                    continue
                require(t not in times, "duplicate hour")
                record = spec.frame(raw, j)
                times[t] = np.array([record[k][0] for k in keys], float)
        require(np.array_equal(sorted(times), clocks), "missing channel values")
        return np.stack([times[t] for t in clocks])

    q = fields("delta", {"flow_up": "m3/s", "flow_down": "m3/s"})
    concentration = fields("delta:quality", SCALARS)
    water = fields("bay:quality", QUALITY)
    channels = [c["element"] for c in cuts]
    target = []
    for c in cuts:
        i, f = c["element"], c["at"]
        require(c["inside"] in ("up", "down") and 0 <= f <= 1, "invalid cut")
        target.append(
            (q[:, 0, i] * (1 - f) + q[:, 1, i] * f) * (1 if c["inside"] == "down" else -1)
        )
    target = np.array(target).T
    donor = np.moveaxis(concentration[:, :, channels], 1, -1)
    paired = build(
        "issued_sturgeon",
        ref,
        clocks,
        start,
        stop,
        bay,
        target.copy(),
        water[:, :2],
        water[:, 2:],
        donor,
    )
    unchanged = build(
        "remapped_sfbofs", ref, clocks, start, stop, noaa, target.copy(), raw_sensors, None, donor
    )
    return paired, unchanged
