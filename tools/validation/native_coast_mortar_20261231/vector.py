"""Cross-issue physical screening of the contact coupling vector fields."""

from collections import Counter

import numpy as np
from hourly import populations
from lifting import Lifting, lift
from operators import diagnose, face_data
from project import Rejected, constrained, model, project
from receipts import parser, require, sources

from audit import save, stat


def strict(g, f, i, grids):
    """Also freeze every incident cell of a protected interior face."""
    marked = np.zeros(g.count + 1, dtype=bool)
    marked[g.owners[f.frozen]] = True
    marked[g.neighbors[f.frozen]] = True
    require(not marked[-1], "ocean in fast mask")
    b, c = marked[g.join.owner], marked[g.receive.owner]
    conflict = b & c & (abs(f.offset) > 1e-6)
    if conflict.any():
        return {
            "error": "opposed frozen triangles",
            "conflicts": int(conflict.sum()),
            "mismatch": float(np.max(abs(f.offset[conflict]))),
        }
    m = model(g, f, False)
    stop = marked[g.owners] | marked[g.neighbors]
    step = np.zeros_like(m.k)
    step[g.pair] = np.where(b, f.bay, f.coast) - m.F0
    infeasible = stop & ((step < m.lo - 1e-6) | (step > m.hi + 1e-6))
    if infeasible.any():
        return {"error": "frozen face outside bound", "conflicts": int(infeasible.sum())}
    m.lo[stop] = m.hi[stop] = step[stop]
    change, _status = project(g, m)
    F = m.F0 + change[g.pair]
    change[g.pair] = F - f.bay
    metrics = diagnose(g, f, F, change)
    point = lift(g, f, i, F, change, grids, locked=(b, c))
    point["water"] = bool(metrics["closure"] and metrics["velocity"])
    point["screen"] &= bool(
        point["water"] and max(point["bay"]["near"], point["coast"]["near"]) < 1e-9
    )
    return point


def sequence(rows):
    valid = [r for r in rows if "error" not in r]
    summary = {
        "hours": len(rows),
        "solved": len(valid),
        "rejected": len(rows) - len(valid),
        "reason": dict(Counter(r["error"] for r in rows if "error" in r)),
        "max_conflicts": max(r.get("conflicts", 0) for r in rows),
        "max_mismatch": max(r.get("mismatch", 0.0) for r in rows),
    }
    return summary, valid


def vector_summary(rows):
    report, valid = sequence(rows)
    if not valid:
        return report
    report.update(
        screens_passed=sum(r["screen"] for r in valid),
        water_passed=sum(r["water"] for r in valid),
        max_flux_residual=max(r["seam"] for r in valid),
        max_split_error=max(r["split_error"] for r in valid),
        max_jump=max(r["jump"] for r in valid),
        max_sampled_jump=max(r["jump_lower"] for r in valid),
        two_way_joined=sum(r["two_way"] for r in valid),
        gross_mean=float(np.mean([r["gross"] for r in valid])),
        salt_psu_m3_s=stat([r["salt"] for r in valid]),
        temperature_degC_m3_s=stat([r["temperature"] for r in valid]),
    )
    for side in ("bay", "coast"):
        fields = [r[side] for r in valid]
        scores = {k + "_max": float(max(r[k] for r in fields)) for k in fields[0] if k != "screen"}
        scores.update(
            passed=sum(r["screen"] for r in fields),
            touched_total=sum(r["touched"] for r in fields),
            protected_total=sum(r["protected_cells"] for r in fields),
        )
        report[side] = scores
    return report


def run(g, limit=None, solver=None):
    grids = Lifting(g, False), Lifting(g, True)
    vectors = []
    locks = []
    for i in range(len(g.clock[:limit])):
        f = face_data(g, i)
        if solver is None:
            try:
                locks.append(strict(g, f, i, grids))
            except Rejected as exc:
                locks.append({"error": str(exc)})
        try:
            F, delta, _status = (solver or constrained)(g, f, False)
            physical = diagnose(g, f, F, delta)
            row = lift(g, f, i, F, delta, grids)
            row["water"] = bool(physical["closure"] and physical["velocity"])
            row["screen"] &= row["water"]
            vectors.append(row)
        except Rejected as exc:
            vectors.append({"error": str(exc)})
        if i % 24 == 0:
            print(i, vectors[-1].get("screen", vectors[-1].get("error")), flush=True)
    report = {key: vector_summary(part) for key, part in populations(vectors, g).items()}
    if locks:
        report["strict"] = {
            key: vector_summary(part) for key, part in populations(locks, g).items()
        }
    return report


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
