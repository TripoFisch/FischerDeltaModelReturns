"""Native edge transports before and after horizontal averaging."""

import itertools
from types import SimpleNamespace

import numpy as np
from acquire import SUPPORT as source_generator
from audit import save, stat
from depth_response import layers, property_report
from fdmr_plugins.fvcom.mesh import element_mean
from pyproj import Geod
from receipt_grid import ensure, origin, parser, step, verify
from scipy import sparse
from support_grid import build


def basis(data):
    g = data.fine
    tri = g.tri
    area = data.original.el_area
    n = len(g.xy)
    proj = sparse.csr_matrix(
        (np.repeat(area, 3), (tri.ravel(), np.repeat(np.arange(len(tri)), 3))), shape=(n, len(tri))
    )
    denom = proj @ np.ones(len(tri))
    ensure(np.all(denom > 0), "unused source vertex")
    return sparse.diags(1 / denom) @ proj


def angle(data, o):
    edge = o.nodes
    c = data.mesh
    lon = c.lon[edge]
    lat = c.lat[edge]
    az, _, length = Geod(ellps="WGS84").inv(lon[:, 0], lat[:, 0], lon[:, 1], lat[:, 1])
    nominal = np.rad2deg(np.arctan2(o.n[:, 1] * -1, o.n[:, 0]))
    # Normal is (dy, -dx), so atan2(dx,dy) gives the azimuth of the tangent.
    diff = (az - nominal + 180) % 360 - 180
    return {
        "gate_angle_degrees": stat(diff[o.gate]),
        "gate_length_ratio": stat(length[o.gate] / o.L[o.gate]),
        "long_edge_angle_degrees": stat(diff[o.L > 300]),
    }


def gate_height(data, o, s):
    mean = 0.5 * (s.a + s.b)
    H = np.sum(mean * data.fine.bed[s.nodes], axis=1)
    depth = np.bincount(s.edge, s.L * H, minlength=len(o.L)) / o.L
    deep = o.gate & (depth > np.median(depth[o.gate]))
    ensure(
        deep.sum() == 1 and o.gate.sum() == 3 and np.all(s.covered[o.gate]), "unverified openings"
    )
    return depth, deep


def faces(data, o, s, proj, a, b, w):
    def blend(k):
        return (1 - w) * getattr(a, k) + w * getattr(b, k)

    height = data.fine.bed + blend("z")
    u = blend("velocity")
    h = data.mesh.depth + blend("stage")
    wet = blend("current")
    edges = o.nodes
    reference = h[edges]
    normal = np.einsum("eji,ei->ej", wet[edges], o.n)
    archived = o.L * (
        reference.mean(1) * normal.mean(1)
        + (reference[:, 1] - reference[:, 0]) * (normal[:, 1] - normal[:, 0]) / 12
    )
    # Transport at the fine element centre. This is evaluated before any averaging.
    transport = height[data.fine.tri].mean(1)[:, None] * u
    nodal = np.column_stack([element_mean(data.original, q)[data.idx] for q in transport.T])
    parent = o.L * np.einsum("ei,ei->e", nodal[edges].mean(1), o.n)
    # Integrate the resolved element values on intercepted segments, accounting
    # for the two half-weights on edges exactly coincident with a fine edge.
    local = np.einsum("ki,ki->k", u[s.cell], o.n[s.edge])
    mean = 0.5 * (s.a + s.b)
    depth = np.einsum("ki,ki->k", height[s.nodes], mean)
    direct = np.bincount(s.edge, s.L * depth * local, minlength=len(o.L))
    # A continuous alternative projects depth transport to fine nodes only.
    vertex = proj @ transport
    value = np.einsum("kni,kn->ki", vertex[s.nodes], mean)
    projected = np.bincount(
        s.edge, s.L * np.einsum("ki,ki->k", value, o.n[s.edge]), minlength=len(o.L)
    )
    return {"archived": archived, "first_moment": parent, "direct": direct, "fine_nodes": projected}


def support(data, o, s, v, valid):
    def coverage(mask):
        return {
            "total": int(mask.sum()),
            "included": int((mask & valid).sum()),
            "area_m2": float(o.area[mask].sum()),
            "outside_m2": float(np.sum(o.area[mask] * (1 - v.coverage[mask]))),
        }

    groups = masks(data, o)
    return dict(
        **{k: coverage(m) for k, m in groups.items()},
        all=coverage(np.ones_like(valid)),
        segments=len(s.cell),
        coincident=s.duplicate,
        complete_edges=int(s.covered.sum()),
        edges=len(o.L),
        pieces=len(v.cell),
        min_area_fraction=float(v.coverage.min()),
        orientation=angle(data, o),
    )


def masks(data, o):
    return {
        "gate": o.touch,
        "exterior": ~data.mesh.inside,
        "interior": data.mesh.inside,
        "selected": np.arange(len(o.area)) == 9820,
    }


def score(volume, o, valid, data):
    out = {}
    for name, region in masks(data, o).items():
        active = valid & region
        area = o.area[active]
        q = volume[:, active]
        ensure(len(area) > 0 and np.isfinite(q).all(), "empty assessment")
        out[name] = {
            "cell_intervals": int(q.size),
            "depth_rms_m_h": float(3600 * np.sqrt(np.sum(q * q / area) / len(q) / np.sum(area))),
            "signed_net_m3_s": stat(q.sum(1)),
            "cell_rms_m3_s": float(np.sqrt(np.mean(q * q))),
        }
    return out


def compare(g, a, rotate=None):
    o, s, v, valid = build(g.mesh, g.fine)
    summary = support(g, o, s, v, valid)
    bed, deep = gate_height(g, o, s)
    ensure(np.all(s.covered[o.gate]), "unsupported opening")
    if rotate is not None:
        rotate(g, o)
    proj = basis(g)
    cases = []
    samples = []
    for lead in source_generator:
        r = step(a, g, lead)
        ensure(
            np.all(r.nodes) and np.all(r.cells) and np.all(r.level + g.fine.bed > 0),
            "mixed wet support",
        )
        velocity = np.column_stack([g.sigma @ x for x in (r.u, r.v)])
        current = np.column_stack((r.coarsened["u"], r.coarsened["v"]))
        item = SimpleNamespace(
            z=r.level, stage=r.coarsened["level"], velocity=velocity, current=current, time=r.time
        )
        item.faces = faces(g, o, s, proj, item, item, 0.0)
        cases.append(item)
        samples.append(layers(g, o, s, r, deep, item.faces, velocity))
    series = {k: [] for k in cases[0].faces}
    resolved = []
    archived = []
    for x, y in itertools.pairwise(cases):
        ensure(y.time - x.time == 3600, "incomplete interval")
        resolved.append(v.matrix @ (y.z - x.z) / 3600)
        archived.append(o.area * (y.stage[g.mesh.tri] - x.stage[g.mesh.tri]).mean(1) / 3600)
        midpoint = faces(g, o, s, proj, x, y, 0.5)
        for key, records in series.items():
            flux = (x.faces[key] + 4 * midpoint[key] + y.faces[key]) / 6
            records.append(o.B @ flux)
    tests = {}
    for key, rows in series.items():
        paired = np.stack(rows)
        tests[key] = {
            "fine": score(paired + np.stack(resolved), o, valid, g),
            "original_storage": score(paired + np.stack(archived), o, valid, g),
        }
    transfer = property_report(samples, o, bed, deep)
    return {
        "coverage": summary,
        "frames": len(cases),
        "intervals": len(resolved),
        "transfer": transfer,
        "water": tests,
    }


if __name__ == "__main__":
    a = parser().parse_args()
    data = origin(a)
    verify(a, data)
    save(a.out, compare(data, a))
