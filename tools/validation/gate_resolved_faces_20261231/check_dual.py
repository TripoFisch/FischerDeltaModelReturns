"""Independent median-dual flux and subtriangle conservation checks."""

import itertools

import numpy as np
import shapely
from acquire import ensure
from audit import save, stat
from dual import flux, integrator, recover, topology
from receipt_grid import origin, parser, verify
from resolved import basis, faces
from scipy import sparse
from support_grid import build
from transit import aperture, diagnostics, frames, quadrature, stack


def controls(t, o, valid):
    # Intersect actual polygons in a separate calculation, including every
    # eligible Gate neighbor and the previously selected diagnostic cell.
    subset = np.flatnonzero(
        valid & (o.touch | (np.arange(len(valid)) == 9820) | (np.arange(len(valid)) % 47 == 0))
    )
    shapes = shapely.polygons(o.triangles[subset])
    raw = shapely.STRtree(shapely.polygons(t.points.reshape(-1, 3, 2)))
    item, cell = raw.query(shapes, predicate="intersects")
    sector = (3 * cell[:, None] + np.arange(3)).ravel()
    row = np.repeat(item, 3)
    pts = np.stack(
        (t.points[sector], t.mid[sector], t.centre[sector], t.mid[t.prev[sector]]), axis=1
    )
    area = shapely.area(shapely.intersection(shapes[row], shapely.polygons(pts)))
    A = sparse.csr_matrix((area, (row, t.node[sector])), shape=(len(subset), len(t.degree)))
    ensure(
        np.max(abs(A @ np.ones(len(t.degree)) / o.area[subset] - 1)) < 1e-7, "dual area mismatch"
    )
    return subset, A


def test(a, data):
    o, s, v, valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    op = integrator(s, t, o)
    subset, A = controls(t, o, valid)
    proj = basis(data)
    cases = frames(a, data)
    storage = np.stack([v.matrix @ (y.z - x.z) / 3600 for x, y in itertools.pairwise(cases)])
    checks = {k: [] for k in ("linear", "element")}
    areas = []
    maps = []
    for r in quadrature(cases):
        areas.append(aperture(data, s, o, r))
        base = faces(data, o, s, proj, r, r, 0.0)
        out = {k: base[k] for k in ("direct", "fine_nodes")}
        for mode, record in checks.items():
            q = recover(t, data.fine.bed + r.z, r.velocity, mode)
            values = flux(op, q)
            err = float(abs(A @ q.density - (o.B @ values)[subset]).max())
            ensure(err < 1e-6, "independent volume check " + str(err))
            out[mode] = values
            record.append((q.balance, err, q.jump))
        maps.append(out)
    quality = {}
    for key, rows in checks.items():
        balance, err, jump = np.array(rows).T
        quality[key] = {
            "max_subtriangle_error_m3_s": stat(balance),
            "max_control_volume_error_m3_s": stat(err),
            "max_primal_change_m3_s": stat(jump),
        }
    results = diagnostics(stack(maps), np.stack(areas), o, valid, data, storage)
    return {
        "steps": len(maps),
        "ordered_pieces": op.count,
        "vertices": len(t.degree),
        "elements": len(t.p),
        "boundary_vertices": int((~t.cyclic).sum()),
        "subtriangles": 2 * len(t.node),
        "checked_cells": len(subset),
        "checked_gate": int(o.touch[subset].sum()),
        "max_degree": int(np.max(t.degree)),
        "verifications": quality,
        "comparison": results,
    }


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
