"""Solve and independently re-integrate the local layer corrections."""

import numpy as np
from acquire import PROPERTIES, ensure
from audit import save
from circulation import local, response
from dual import flux, integrator, recover, topology
from joint import make_limits, project, rewritten
from joint_check import raw_faces
from pyproj import Transformer
from receipt_grid import origin, parser, step, verify
from speed import convention
from support_grid import build


def integrate(t, h, vel, x, q, op):
    rows = []
    budget = 0.0
    for value, u in zip(q, vel, strict=True):
        item = rewritten(t, recover(t, h, u, "linear"), x.tr, value)
        rows.append(flux(op, item))
        budget = max(budget, item.error)
    return np.stack(rows), budget


def opposite(estimated, direct, area, support):
    return (
        (estimated * direct < 0)
        & (abs(estimated) > 0.10 * area)
        & (abs(direct) > 0.10 * area)
        & support
    )


def check(t, h, vel, x, q, original, bulk, base, anchor, op, o, table, direct, area, mask):
    full, budget = integrate(t, h, vel, x, q, op)
    projected = base + (table @ (q - original).T).T
    response_err = float(abs(full - projected).max())
    err = float(abs(full[:, o.gate] - base[:, o.gate]).max())
    target = x.sigma @ q
    imposed = flux(op, rewritten(t, x.bulk, x.tr, target))
    mismatch = float(abs(x.sigma @ full - imposed).max())
    mean_delta = float(abs(x.sigma @ full - anchor).max())
    active = opposite(full, direct, area, mask)
    opposed = (full * direct < 0) & mask
    fine = x.agree & (q * x.mean < 0) & (abs(q) > 0.10 * x.tr.area)
    half = int(np.sum((q < x.lo - 1e-6) | (q > x.hi + 1e-6)))
    depth = int(np.sum((target < x.tr.lo - 1e-6) | (target > x.tr.hi + 1e-6)))
    coarse = opposite(imposed, x.sigma @ direct, area, mask)
    adjustment = abs(full[:, mask] - base[:, mask]) / area[mask]
    same = (abs(base) > 0.10 * area) & (base * direct > 0) & (abs(direct) > 0.10 * area) & mask
    changed_sign = np.sum(same & (full * direct < 0))
    return {
        "active": int(active.sum()),
        "near_slack": int(np.sum(opposed & ~active)),
        "fine": int(fine.sum()),
        "changed_agreement": int(changed_sign),
        "mean_conflict": int(coarse.sum()),
        "adjusted_mean_max_m3_s": float(abs(target - bulk).max()),
        "sector_mean_m3_s": mean_delta,
        "violation": half,
        "bulk_violation": depth,
        "max_cell_adjustment_m_s": float(adjustment.max()),
        "response_error_m3_s": response_err,
        "gate_error_m3_s": err,
        "additivity_error_m3_s": mismatch,
        "budget_error_m3_s": budget,
        "largest_changes": int(np.sum(adjustment > 0.10)),
    }


def frame(t, o, s, data, r, op, c, z, table):
    h = data.fine.bed + r.level
    u = r.u.astype(float)
    v = r.v.astype(float)
    vel = np.stack((c * u - z * v, z * u + c * v), axis=-1)
    area, direct = raw_faces(h, s, o, vel)
    x = make_limits(t, h, vel, data.sigma)
    a = np.maximum(x.tr.lo, x.sigma @ x.lo)
    b = np.minimum(x.tr.hi, x.sigma @ x.hi)
    ensure(np.all(a <= b), "disjoint layer constraints")
    bulk = np.clip(x.bounded.r[x.tr.i], a, b)
    q = project(x.raw, x.lo, x.hi, bulk, x.sigma)
    base, balance = integrate(t, h, vel, x, q, op)
    anchor = flux(op, rewritten(t, x.bulk, x.tr, bulk))
    ensure(np.max(abs(x.sigma @ base - anchor)) < 1e-6, "baseline sum")
    mask = s.covered & (o.degree == 2)
    active = opposite(base, direct, area, mask)
    bad = np.flatnonzero(np.any(active, axis=0))
    grid = Transformer.from_crs(26942, 4269, always_xy=True)
    record = []
    for j in bad:
        lon, lat = grid.transform(*o.points[j].mean(0))
        hit = np.flatnonzero(active[:, j])
        record.append(
            {
                "edge": int(j),
                "lon": lon,
                "lat": lat,
                "area_m2": float(area[j]),
                "layers": hit.tolist(),
                "reference_m_s": (direct[hit, j] / area[j]).tolist(),
                "before_m_s": (base[hit, j] / area[j]).tolist(),
            }
        )
    result = {}
    for mode in ["circulation", "sector", "free_mean"]:
        if not len(bad):
            modified = q
            info = {"status": "no conflict"}
        else:
            modified, info = local(t, x, table, bad, area, mode, q, bulk, base, direct, o)
        if modified is not None:
            info["check"] = check(
                t, h, vel, x, modified, q, bulk, base, anchor, op, o, table, direct, area, mask
            )
        result[mode] = info
    return {
        "lead": r.lead,
        "base_budget_error_m3_s": balance,
        "active": int(active.sum()),
        "conflicts": record,
        "results": result,
    }


def test(a, data):
    o, s, _v, _valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    _, c, z = convention(a, t)
    op = integrator(s, t, o)
    table = response(t, op)
    return {"frames": [frame(t, o, s, data, step(a, data, k), op, c, z, table) for k in PROPERTIES]}


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
