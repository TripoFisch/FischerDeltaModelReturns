"""The six active layers at one exact fine edge, inspected independently."""

import numpy as np
from acquire import PROPERTIES, ensure
from audit import save
from check_circulation import check, integrate
from circulation import local, response
from dual import integrator, topology
from joint import make_limits, project
from joint_check import raw_faces
from receipt_grid import origin, parser, step, verify
from resolved import basis, faces
from speed import convention
from support_grid import build, cross
from transit import frames

EDGE = 18159


def ambiguity(t, o, s, data, r, c, z, x, base):
    i = EDGE
    ids = np.flatnonzero(s.edge == i)
    node = data.mesh.raw_nodes[o.nodes[i]]
    width = o.L[i]
    ensure(len(ids) == 2 and np.max(abs(s.L[ids] - width * 0.5)) < 1e-7, "not an exact pair")
    ensure(np.all(np.sum(np.isin(s.nodes[ids], node), axis=1) == 2), "different endpoints")
    cell = s.cell[ids]
    u = r.u[:, cell].astype(float)
    v = r.v[:, cell].astype(float)
    n = o.n[i]
    normal = n[0] * (u * c[cell] - v * z[cell]) + n[1] * (u * z[cell] + v * c[cell])
    area = width * (data.fine.bed[node] + r.level[node]).mean()
    ensure(np.max(abs(normal.mean(1) - x[:, i] / area)) < 1e-8, "noncanonical average")
    return {
        "edge": i,
        "width_m": float(width),
        "area_m2": float(area),
        "nodes": node.tolist(),
        "cells": cell.tolist(),
        "triangle_beds_m": data.fine.bed[s.nodes[ids]].tolist(),
        "source_profiles_m_s": normal.T.tolist(),
        "direct_m_s": (x[:, i] / area).tolist(),
        "candidate_m_s": (base[:, i] / area).tolist(),
        "source_means_m_s": (data.sigma @ normal).tolist(),
        "direct_mean_m_s": float(data.sigma @ x[:, i] / area),
        "candidate_mean_m_s": float(data.sigma @ base[:, i] / area),
        "opposing_layers": int(np.sum(normal[:, 0] * normal[:, 1] < 0)),
    }


def adjacent(a, t, o, s, data, r, c, z, vel, direct, base):
    before = step(a, data, r.lead - 1)
    after = step(a, data, r.lead + 1)
    ensure(after.time - before.time == 7200, "no centred derivative")
    dz = (after.level - before.level) / 7200
    node = data.mesh.raw_nodes[o.nodes[EDGE]]
    h = data.fine.bed + r.level
    out = []
    for e in s.cell[s.edge == EDGE]:
        tri = t.p[e]
        xy = data.fine.xy[tri]
        tangent = np.roll(xy, -1, axis=0) - xy
        area = cross(tangent[0], tangent[1]) * 0.5
        H = 0.5 * (h[tri] + np.roll(h[tri], -1))
        N = np.column_stack((tangent[:, 1], -tangent[:, 0]))
        idx = np.flatnonzero(np.isin(tri, node) & np.isin(np.roll(tri, -1), node))
        ensure(len(idx) == 1 and area > 0, "unknown position")
        i = idx[0]
        sign = 1.0 if tri[i] == node[0] else -1.0
        ensure(np.max(abs(N[i] - sign * o.n[EDGE] * o.L[EDGE])) < 1e-6, "reversed edge")
        U = data.sigma @ vel[:, e, :]
        own = H * (N @ U)
        other = own.sum() - own[i]
        change = dz[tri].mean()
        selected = {
            "own": sign * own[i],
            "direct": data.sigma @ direct[:, EDGE],
            "bounded": data.sigma @ base[:, EDGE],
        }
        required = {
            k: float(-3600 * (other + sign * value) / area) for k, value in selected.items()
        }
        out.append(
            {
                "element": int(e),
                "cell_area_m2": float(area),
                "storage_m3_s": float(area * change),
                "surface_change_m_h": float(3600 * change),
                "other_outward_m3_s": float(other),
                "inferred_common_m3_s": float(sign * (-area * change - other)),
                "inferred_common_m_s": float(sign * (-area * change - other) / (H[i] * o.L[EDGE])),
                "normal_flow_m3_s": {k: float(v) for k, v in selected.items()},
                "required_surface_m_h": required,
            }
        )
    return out


def stronger(a, t, o, s, data, r, c, z, vel, area, direct, h, x, bulk, q, base, op, table):
    i = EDGE
    ix = np.flatnonzero(
        (abs(direct[:, i]) > 0.10 * area[i])
        & (abs(base[:, i]) > 0.10 * area[i])
        & (base[:, i] * direct[:, i] < 0)
    )
    ensure(np.array_equal(ix, np.arange(6)), "other layers")
    full = s.covered & (o.degree == 2)
    target = np.array([i])
    anchor = x.sigma @ base
    trials = {}
    for label, minimum, maximum in (
        ("sign", 1e-8, False),
        ("active", 0.10, False),
        ("direct", None, False),
        ("limit", 0.0, True),
    ):
        options = {}
        for mode in ["circulation", "sector", "free_mean"]:
            val, info = local(
                t, x, table, target, area, mode, q, bulk, base, direct, o, minimum, maximum
            )
            if val is not None:
                info["check"] = check(
                    t, h, vel, x, val, q, bulk, base, anchor, op, o, table, direct, area, full
                )
                after = base + (table @ (val - q).T).T
                speed = after[:, i] / area[i]
                info["signed_m_s"] = speed[ix].tolist()
                info["new_mean_m_s"] = float(x.sigma @ speed)
                info["mean_m3_s"] = float(x.sigma @ after[:, i])
                info["max_local_half_speed_change_m_s"] = float(np.max(abs(val - q) / x.tr.area))
                wanted = (
                    info["largest_signed_lower_bound_m_s"]
                    if maximum
                    else minimum
                    if minimum is not None
                    else abs(direct[ix, i]) / area[i]
                )
                ensure(np.min(speed[ix] - wanted) > -1e-7, "missed activation")
            options[mode] = info
        trials[label] = options
    density = op.j[i]
    effect = float(abs(density).max())
    ensure(effect < 1e-10, "artificial diagonal is material")
    return {
        "trials": trials,
        "adjacent": adjacent(a, t, o, s, data, r, c, z, vel, direct, base),
        "max_diagonal_response": effect,
        "explanation": "The edge is a full original primal edge. Changing only the internal diagonal cannot change the normal integral.",
    }


def test(a, data):
    o, s, v, _valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    _, c, z = convention(a, t)
    op = integrator(s, t, o)
    table = response(t, op)
    proj = basis(data)
    earlier = frames(a, data)
    context = []
    for k in PROPERTIES:
        r = step(a, data, k)
        h = data.fine.bed + r.level
        u, v = r.u.astype(float), r.v.astype(float)
        vel = np.stack((u * c - v * z, u * z + v * c), axis=-1)
        area, direct = raw_faces(h, s, o, vel)
        x = make_limits(t, h, vel, data.sigma)
        low = np.maximum(x.tr.lo, x.sigma @ x.lo)
        high = np.minimum(x.tr.hi, x.sigma @ x.hi)
        ensure(np.all(low <= high), "disjoint bulk and layer constraints")
        bulk = np.clip(x.bounded.r[x.tr.i], low, high)
        q = project(x.raw, x.lo, x.hi, bulk, x.sigma)
        base, err = integrate(t, h, vel, x, q, op)
        ensure(err < 1e-6, "altered water")
        y = next(m for m in earlier if m.time == r.time)
        archived = faces(data, o, s, proj, y, y, 0.0)["archived"][EDGE]
        item = ambiguity(t, o, s, data, r, c, z, direct, base)
        item.update(
            lead=k,
            archived_m3_s=float(archived),
            archived_over_true_aperture_m_s=float(archived / area[EDGE]),
        )
        context.append(item)
        if k == 12:
            evidence = stronger(
                a, t, o, s, data, r, c, z, vel, area, direct, h, x, bulk, q, base, op, table
            )
    return {"profiles": context, "detail": evidence}


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
