"""Read the issued Bay currents and locate the archived survey corridors."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import day, save
from pyproj import Proj, Transformer
from receipt_grid import origin, verify
from scipy.sparse.csgraph import connected_components
from support_grid import build
from transit import frames

ATLAS = "d3c30fbf4cacdbf3c0c441cb7bef8e3b67d96be1e7da7d0da4c952c2162687ac"
NAMES = (
    "central",
    "san_pablo",
    "west_carq",
    "east_carq",
    "port_chicago",
    "su_islands",
    "northern_gap",
)


def parser():
    p = argparse.ArgumentParser()
    for k in ("first", "data", "geom", "raw", "survey", "out"):
        p.add_argument(k, type=lambda x: Path(x).resolve())
    return p


def archive(a, d):
    name = "2026-12-31.fdf"
    raw = (a.data / name).read_bytes()
    digest = sha256(raw).hexdigest()
    ensure(d.meta["files"][name]["sha256"] == digest, "different published field")
    f = day(raw)
    ensure(
        f.reach == "bay"
        and f.elements == len(d.mesh.xy)
        and f.stride == 3600
        and f.layers == 1
        and len(f.times) == 24
        and np.all(np.diff(f.times) == 3600),
        "FDF support",
    )

    def read(k, unit):
        c = f.column(k)
        ensure(c.unit == unit, "wrong unit")
        return c.decode(f.raw(raw, c))[:, 0, :].astype(float)

    uv = np.stack([read(k, "m/s") for k in ("u", "v")], axis=-1)
    stage = read("level", "m")
    angle = np.deg2rad(Proj(26942).get_factors(d.mesh.lon, d.mesh.lat).meridian_convergence)
    c, z = np.cos(angle), np.sin(angle)

    def projected(velocity):
        u, v = velocity.T
        return np.column_stack((u * c - v * z, u * z + v * c))

    cases = frames(a, d)
    for case in cases:
        idx = np.flatnonzero(np.array(f.times) == case.time)
        ensure(len(idx) == 1 and case.time > d.meta["published"], "unpaired frame")
        case.released = projected(uv[idx[0]])
        case.level = stage[idx[0]]
        case.averaged = projected(case.current)
        ensure(
            np.all(np.isfinite(case.released)) and np.all(case.level + d.mesh.depth > 0),
            "missing or dry published values",
        )
    return cases, digest


def survey(a):
    raw = a.survey.read_bytes()
    ensure(sha256(raw).hexdigest() == ATLAS, "different sections")
    r = json.loads(raw)
    ensure(
        r["equivalent_msl_navd88"] == 0.969 and len(r["coordinates"]) == 7,
        "survey datum or coverage",
    )
    return r


def catalog(r):
    # Preserve the prior 25 m centreline resampling, 10 m section sampling
    # positions and 800 m tangent distance, then map to this source plane.
    utm = Transformer.from_crs(4326, 26910, always_xy=True)
    local = Transformer.from_crs(26910, 26942, always_xy=True)
    proj = Transformer.from_crs(4326, 26942, always_xy=True)
    routes = []
    for index, points in enumerate(r["coordinates"]):
        path = np.column_stack(utm.transform(*np.array(points).T))
        dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        grid = np.linspace(0, dist[-1], int(np.ceil(dist[-1] / 25.0)) + 1)
        xy = np.column_stack([np.interp(grid, dist, p) for p in path.T])
        profile = r["profiles"][str(index)]
        ensure(abs(profile["length"] - grid[-1]) < 1e-5, "changed survey path")
        station = profile["sections"]
        centers = np.array([s["along"] for s in station])
        widths = np.array([s["connected"]["width"] for s in station])
        ensure(len(centers) == 7 and np.min(widths) > 0, "missing survey sections")

        def at(s, grid=grid, xy=xy):
            return np.column_stack([np.interp(s, grid, x) for x in xy.T])

        center = at(centers)
        check = np.column_stack(utm.transform(*np.array([[s["lon"], s["lat"]] for s in station]).T))
        ensure(np.max(abs(center - check)) < 1e-5, "centreline mismatch")
        axis = at(centers + 800) - at(centers - 800)
        normal = np.column_stack((-axis[:, 1], axis[:, 0])) / np.linalg.norm(axis, axis=1)[:, None]
        span = (
            center[:, None, :] + np.array([-14000.0, 14000.0])[None, :, None] * normal[:, None, :]
        )
        endpoints = np.stack(local.transform(span[:, :, 0], span[:, :, 1]), axis=-1)
        line = np.column_stack(proj.transform(*np.array(points).T))
        centre = np.column_stack(local.transform(*center.T))
        routes.append(
            SimpleNamespace(
                index=index,
                name=NAMES[index],
                survey=station,
                chain=centers / grid[-1],
                widths=widths,
                line=line,
                sections=endpoints,
                center=centre,
                mapped=len(profile["offmap"]) == 0,
            )
        )
    return routes


def distance(route, points):
    tangent = np.diff(route.line, axis=0)
    length = np.linalg.norm(tangent, axis=1)
    axis = tangent / length[:, None]
    rel = points[:, None, :] - route.line[None, :-1, :]
    along = np.einsum("uki,ki->uk", rel, axis).clip(0, length)
    d = np.linalg.norm(rel - along[:, :, None] * axis, axis=2)
    seg = np.argmin(d, axis=1)
    row = np.arange(len(points))
    chain = (np.r_[0, np.cumsum(length)][seg] + along[row, seg]) / length.sum()
    distance = d[row, seg]
    mask = (
        (chain > 1e-12)
        & (chain < 1 - 1e-12)
        & (distance <= 0.5 * np.interp(chain, route.chain, route.widths))
    )
    return mask, distance


def labels(routes, o):
    xy = o.triangles.mean(1)
    choices = []
    detail = {}
    for r in routes:
        mask, dist = distance(r, xy)
        if not r.mapped:
            ensure(r.index == 6, "unexpected dry interruption")
            continue
        pick = np.flatnonzero(mask)
        selected = o.B[pick]
        num, lab = connected_components(selected @ selected.T, directed=False)
        ensure(len(pick) > 0, "unrepresented route")
        main = pick[lab == lab[np.argmin(dist[pick])]]
        active = np.zeros(len(xy), bool)
        active[main] = True
        choices.append(np.where(active, dist, np.inf))
        detail[r.name] = {"candidates": len(pick), "components": int(num), "connected": len(main)}
    table = np.stack(choices)
    owner = np.where(np.isfinite(table).any(0), table.argmin(0), -1)
    for k, name in enumerate(NAMES[:6]):
        detail[name]["exclusive"] = int(np.sum(owner == k))
    return owner, detail, int(np.sum(np.isfinite(table).sum(0) > 1))


def depth_groups(depth):
    return {
        "all": np.ones(len(depth), bool),
        "shallow": depth <= 1.6,
        "transition": (depth > 1.6) & (depth < 4),
        "channel": depth >= 4,
        "core": depth >= 10,
        "over_1_6": depth > 1.6,
    }


def sites(owner):
    active = {name: owner == i for i, name in enumerate(NAMES[:6])}
    active["transfer"] = owner >= 2
    return active


def support(a):
    d = origin(a)
    receipt = verify(a, d)
    cases, digest = archive(a, d)
    records = survey(a)
    routes = catalog(records)
    o, _s, v, complete = build(d.mesh, d.fine)
    owner, assign, overlap = labels(routes, o)
    area = v.matrix @ np.ones(len(d.fine.bed))
    bed = v.matrix @ d.fine.bed / area
    recorded = d.mesh.depth[d.mesh.tri].mean(1)
    expose = {}
    for name, chosen in sites(owner).items():
        details = {}
        for zone, m in depth_groups(recorded).items():
            use = m & chosen
            details[zone] = {
                "count": int(use.sum()),
                "complete": int((use & complete).sum()),
                "nominal_area_m2": float(o.area[use].sum()),
                "area_m2": float(area[use].sum()),
                "shelf_class_change": int(np.sum(use & ~depth_groups(bed)[zone])),
            }
        expose[name] = details
    return {
        "first": receipt["records"][0]["time"],
        "last": receipt["records"][-1]["time"],
        "frames": len(cases),
        "issue_index": d.meta["index"],
        "published": receipt["availability"],
        "fdf_sha256": digest,
        "sections_sha256": ATLAS,
        "atlas_sha256": records["atlas_sha256"],
        "datum_navd88_m": records["equivalent_msl_navd88"],
        "assignment": assign,
        "multiple_owners": overlap,
        "withheld": [r.name for r in routes if not r.mapped],
        "regions": expose,
    }


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, support(a))
