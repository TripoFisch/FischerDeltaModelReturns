"""Integrate true water portions and exposed fine-boundary faces of cut cells."""

import itertools
from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from audit import save, stat
from dual import flux, integrator, recover, topology
from receipt_grid import origin, parser, verify
from resolved import basis, faces, score
from scipy import sparse
from support_grid import bary, build, cross
from transit import frames, quadrature


def overlap(t, o, selected, sector=False):
    subset = np.flatnonzero(selected)
    # A second integration path, independent of all line intersections.
    polygons = shapely.polygons(o.triangles[subset])
    source = shapely.STRtree(shapely.polygons(t.points.reshape(-1, 3, 2)))
    row, element = source.query(polygons, predicate="intersects")
    k = (3 * element[:, None] + np.arange(3)).ravel()
    idx = np.repeat(row, 3)
    vertices = np.stack((t.points[k], t.mid[k], t.centre[k], t.mid[t.prev[k]]), axis=1)
    wet = shapely.area(shapely.intersection(polygons[idx], shapely.polygons(vertices)))
    columns = k if sector else t.node[k]
    dimension = len(t.node) if sector else len(t.degree)
    out = sparse.csr_matrix((wet, (idx, columns)), shape=(len(subset), dimension))
    area = out @ np.ones(dimension)
    return subset, out, area


def external(t, o):
    # Intersect each complete outward-oriented external fine edge against
    # every coarse polygon it touches. The interior fine water is to its left.
    border = np.flatnonzero(~t.shared)
    xy = np.stack((t.points[border], t.points[t.next[border]]), axis=1)
    member, parent = shapely.STRtree(shapely.polygons(o.triangles)).query(
        shapely.linestrings(xy), predicate="intersects"
    )
    x, y = xy[member, 0], xy[member, 1]
    a = bary(x, o.triangles[parent])
    b = bary(y, o.triangles[parent])
    d = b - a
    z = np.divide(-a, d, out=np.zeros_like(a), where=d != 0)
    lo = np.max(np.where(d > 0, z, 0.0), axis=1).clip(0, 1)
    hi = np.min(np.where(d < 0, z, 1.0), axis=1).clip(0, 1)
    keep = (hi - lo > 1e-10) & ~np.any((d == 0) & (a < 0), axis=1)
    # For exact shared edges the wet neighbor already counts its outward
    # transfer in B@flux. The dry neighbor counted an inward contribution
    # without a supporting polygon. Add it back only on that dry side.
    on_edge = np.any((a == 0) & (b == 0), axis=1)
    positive = cross(y - x, o.triangles[parent].mean(1) - x) > 0
    keep &= ~(on_edge & positive)
    parent, member, lo, hi, on_edge = (v[keep] for v in [parent, member, lo, hi, on_edge])
    sector = border[member]
    portion = hi - lo
    length = np.linalg.norm(xy[member, 1] - xy[member, 0], axis=1) * portion
    first = 2 * np.maximum(np.minimum(hi, 0.5) - lo, 0)
    last = 2 * portion - first
    ensure(np.all(first <= 1 + 1e-9) and np.all(last <= 1 + 1e-9), "half-edge overlap")
    return SimpleNamespace(
        parent=parent,
        sector=sector,
        first=first,
        last=last,
        length=length,
        mid=(lo + hi) / 2,
        portion=portion,
        on_edge=on_edge,
    )


def outside(t, b, q):
    i = b.sector
    return b.first * q.r[i] + b.last * q.left[t.next[i]]


def vertex_outside(t, b, transport):
    i = b.sector
    h = b.mid[:, None]
    val = (1 - h) * transport[t.node[i]] + h * transport[t.node[t.next[i]]]
    return np.einsum("ki,ki->k", val, t.outward[i]) * (2 * b.portion)


def evaluate(data, o, area, selected, divergence, storage):
    shape = SimpleNamespace(**{**vars(o), "area": area})
    values = np.stack(divergence)
    simpson = (values[0:-1:2] + 4 * values[1::2] + values[2::2]) / 6
    mismatch = simpson + storage
    report = score(mismatch, shape, selected, data)
    return report, mismatch


def test(a, data):
    o, s, v, valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    op = integrator(s, t, o)
    proj = basis(data)
    b = external(t, o)
    subset, matrix, checked = overlap(t, o, ~valid)
    area = np.asarray(v.matrix.sum(axis=1)).ravel()
    ensure(np.max(abs(checked - area[subset]) / o.area[subset]) < 1e-7, "area mismatch")
    ensure(np.min(area) > 0, "empty intersection")
    uncovered = np.bincount(b.parent, weights=b.length * (~b.on_edge), minlength=len(valid))
    cases = frames(a, data)
    storage = np.stack([v.matrix @ (y.z - x.z) / 3600 for x, y in itertools.pairwise(cases)])
    rows = {k: [] for k in ["fine_nodes", "linear", "element"]}
    checks = {k: [] for k in ["linear", "element"]}
    exposed = {k: [] for k in rows}
    for r in quadrature(cases):
        height = data.fine.bed + r.z

        def apply(key, side, added):
            correction = np.bincount(b.parent, added, minlength=len(valid))
            rows[key].append(o.B @ side + correction)
            exposed[key].append(added[~b.on_edge].sum())

        carrier = faces(data, o, s, proj, r, r, 0.0)["fine_nodes"]
        moment = height[data.fine.tri].mean(1)[:, None] * r.velocity
        apply("fine_nodes", carrier, vertex_outside(t, b, proj @ moment))
        for mode, record in checks.items():
            q = recover(t, height, r.velocity, mode)
            apply(mode, flux(op, q), outside(t, b, q))
            discrepancy = rows[mode][-1][subset] - matrix @ q.density
            record.append(abs(discrepancy))
    eligibility = np.ones(len(valid), bool)
    verification = {}
    for mode, errs in checks.items():
        error = np.max(errs, axis=0)
        fail = error > 1e-6
        eligibility[subset[fail]] = False
        verification[mode] = {
            "maximum": stat(error),
            "failed": subset[fail].tolist(),
            "worst_cell": int(subset[np.argmax(error)]),
        }
    report = {}
    clipped = eligibility & ~valid
    for k, series in rows.items():
        result, residual = evaluate(data, o, area, eligibility, series, storage)
        if np.any(clipped):
            q = residual[:, clipped]
            result["partial"] = {
                "cells": int(clipped.sum()),
                "signed_net_m3_s": stat(q.sum(1)),
                "cell_rms_m3_s": float(np.sqrt(np.mean(q * q))),
                "depth_rms_m_h": float(
                    3600 * np.sqrt(np.sum(q * q / area[clipped]) / len(q) / np.sum(area[clipped]))
                ),
            }
        report[k] = {"water": result, "exposed_net_m3_s": stat(np.array(exposed[k])[::2])}
    return {
        "partial": len(subset),
        "verified": int(clipped.sum()),
        "intersections": len(b.parent),
        "gate_intact": int(np.sum(o.touch & valid)),
        "gate_accepted": int(np.sum(o.touch & eligibility)),
        "external_length_m": float(uncovered.sum()),
        "coincident_corrections": int(np.sum(b.on_edge)),
        "clipped_area_m2": float(area[~valid].sum()),
        "nominal_area_m2": float(o.area[~valid].sum()),
        "minimum_m2": float(area.min()),
        "minimum_fraction": float(np.min(area / o.area)),
        "full_cells_with_intersections": int(np.sum(valid & (uncovered > 1e-7))),
        "maximum_area_difference_m2": float(np.max(abs(checked - area[subset]))),
        "verification_m3_s": verification,
        "comparison": report,
    }


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
