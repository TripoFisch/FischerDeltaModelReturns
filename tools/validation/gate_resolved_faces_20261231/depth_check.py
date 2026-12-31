"""Does the median reconstruction preserve signed water and layered tracer flux?"""

from types import SimpleNamespace

import numpy as np
from acquire import PROPERTIES, ensure
from audit import save, stat
from dual import flux, integrator, recover, split, topology
from receipt_grid import origin, parser, step, verify
from resolved import basis, faces, gate_height
from support_grid import bary, build


def samples(data, t, o, s):
    keep = o.gate[s.edge]
    ss = SimpleNamespace(**{k: getattr(s, k)[keep] for k in ("a", "b", "L", "cell", "edge")})
    p = split(ss, t)
    j = p.sector
    mid = t.mid[np.where(p.positive, j, t.prev[j])]
    offset = t.points[j]
    normal = (p.length * o.sign[p.edge] / t.sector[j])[:, None] * o.n[p.edge]

    def dot(d):
        return np.einsum("ki,ki->k", normal, d)

    node = t.p[t.cell[j]]
    w = bary(p.point, data.fine.xy[node])
    ensure(np.min(w) > -1e-7, "outside tracer support")
    return SimpleNamespace(
        piece=p,
        primary=dot(offset - t.centre[j]),
        diagonal=np.where(p.positive, 1.0, -1.0) * dot(offset - mid),
        d=0.5 * dot(p.point - offset),
        node=node,
        w=w,
    )


def one(r, data, t, o, s, p, op, deep, proj):
    height = data.fine.bed + r.level
    y = p.piece
    j = y.sector
    vel = np.column_stack((data.sigma @ r.u, data.sigma @ r.v))
    q0 = flux(op, recover(t, height, vel, "linear"))
    original = SimpleNamespace(
        z=r.level,
        velocity=vel,
        stage=r.coarsened["level"],
        current=np.column_stack((r.coarsened["u"], r.coarsened["v"])),
    )
    direct = faces(data, o, s, proj, original, original, 0.0)["direct"]
    area = y.length * np.sum(p.w * height[p.node], axis=1)
    qlayers = []
    for ui, vi, weight in zip(r.u, r.v, data.sigma, strict=True):
        q = recover(t, height, np.column_stack((ui, vi)).astype(float), "linear")
        normal = (
            p.primary * np.where(y.positive, q.r[j], q.left[j])
            + p.diagonal * q.j[j]
            + p.d * q.target[j]
        )
        qlayers.append(weight * normal)
    dual = np.stack(qlayers)
    raw = (r.u[:, t.cell[j]] * o.n[y.edge, 0] + r.v[:, t.cell[j]] * o.n[y.edge, 1]) * o.sign[y.edge]
    untouched = raw * area * data.sigma[:, None]
    fields = {k: np.einsum("ski,ki->sk", v[:, p.node], p.w) for k, v in r.quality.items()}
    # The direct tracer flux involves two affine factors. Use their endpoint
    # covariance on each original intercepted segment.
    idx = o.gate[s.edge]
    a, b = s.a[idx], s.b[idx]
    signs = o.sign[s.edge[idx]]
    n = o.n[s.edge[idx]]
    tri = s.nodes[idx]
    dh = np.einsum("ki,ki->k", height[tri], b - a)
    hh = np.einsum("ki,ki->k", height[tri], (a + b) / 2)
    un = (r.u[:, s.cell[idx]] * n[:, 0] + r.v[:, s.cell[idx]] * n[:, 1]) * signs
    weights = data.sigma[:, None]
    source = {}
    for key, val in r.quality.items():
        dc = np.einsum("ski,ki->sk", val[:, tri], b - a)
        cc = np.einsum("ski,ki->sk", val[:, tri], (a + b) / 2)
        moment = hh * cc + dh * dc / 12
        source[key] = (
            s.L[idx] * weights * un * moment,
            s.L[idx] * (data.sigma @ un) * (data.sigma @ moment),
        )
    out = {}
    for label, mask in (("all", o.gate), ("deep", deep), ("shallow", o.gate & ~deep)):
        use = mask[y.edge]
        original_mask = mask[s.edge[idx]]
        interval = {}
        for key, q, bulk in (("median", dual, q0), ("direct", untouched, direct)):
            summed = q[:, use].sum(0)
            gross = float(abs(q[:, use]).sum())
            signed = float(summed.sum())
            err = abs(signed - float(o.sign[mask] @ bulk[mask]))
            ensure(err <= 1e-6, "layer additivity")
            speed = q[:, use] / (area[use] * weights)
            property_flux = {}
            for field, values in fields.items():
                if key == "median":
                    full = float((q[:, use] * values[:, use]).sum())
                    mean = float(summed @ (data.sigma @ values[:, use]))
                else:
                    full = float(source[field][0][:, original_mask].sum())
                    mean = float(source[field][1][original_mask].sum())
                property_flux[field] = {"full": full, "bulk": mean, "covariance": full - mean}
            interval[key] = {
                "signed_m3_s": signed,
                "gross_m3_s": gross,
                "layer_water_error_m3_s": err,
                "gross_loss_m3_s": gross - float(abs(summed).sum()),
                "rms_surface_bed_m_s": float(
                    np.sqrt(np.average((speed[0] - speed[-1]) ** 2, weights=area[use]))
                ),
                "tracers": property_flux,
            }
        out[label] = interval
    return out


def report(a, data):
    o, s, _v, _valid = build(data.mesh, data.fine)
    _, deep = gate_height(data, o, s)
    t = topology(data.fine)
    op = integrator(s, t, o)
    proj = basis(data)
    p = samples(data, t, o, s)
    rows = [one(step(a, data, k), data, t, o, s, p, op, deep, proj) for k in PROPERTIES]
    stats = {}
    for label in rows[0]:
        tests = {}
        for kind in ["direct", "median"]:
            trial = [r[label][kind] for r in rows]
            tests[kind] = {
                k: stat(np.array([q[k] for q in trial])) for k in trial[0] if k != "tracers"
            }
            tests[kind]["tracers"] = {
                field: {
                    name: stat(np.array([q["tracers"][field][name] for q in trial]))
                    for name in ["full", "bulk", "covariance"]
                }
                for field in trial[0]["tracers"]
            }
        tests["median_minus_direct"] = {
            field: stat(
                np.array(
                    [
                        q[label]["median"]["tracers"][field]["full"]
                        - q[label]["direct"]["tracers"][field]["full"]
                        for q in rows
                    ]
                )
            )
            for field in ["salinity", "temperature"]
        }
        stats[label] = tests
    return {"leads": list(PROPERTIES), "pieces": len(p.w), "stats": stats}


if __name__ == "__main__":
    a = parser().parse_args()
    data = origin(a)
    verify(a, data)
    save(a.out, report(a, data))
