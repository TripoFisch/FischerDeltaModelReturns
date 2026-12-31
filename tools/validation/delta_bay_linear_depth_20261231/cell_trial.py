"""Compare four independent boundary representations on an issued mesh pair."""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "delta_bay_coupling_20261231"))
from elements import Cells
from recover import require

from audit import (
    Edition,
    aggregate,
    save,
    seam,
    shared_inputs,
    stat,
    subset,
    utc,
    windows,
)

CASES = ("delivered", "local", "rt", "bubble", "limit")


def mesh_data(g, keys, old, du, case, factory=Cells):
    cells = factory(g, keys)
    depth = old[:, 2] + g.depth
    stats = {}
    material = initial = 0.0
    budget = {"midpoint": [], "integral": []}
    for start in range(0, len(old), 12):
        rows = slice(start, start + 12)
        middle, exact, info, before, after = cells.measurements(
            old[rows, :2].astype(float), du[rows], depth[rows], case
        )
        for key, val in info.items():
            if key in ("critical", "dry"):
                stats[key] = stats.get(key, 0) + val
            else:
                stats[key] = max(stats.get(key, 0), val)
        budget["midpoint"].append(middle)
        budget["integral"].append(exact)
        initial += float(before.sum())
        material += float(after.sum())
    require(initial > 0 and material >= 0, "invalid energy")
    stats["integrated_energy_ratio"] = material / initial
    stats["exterior_edges"] = len(cells.ext)
    stats["boundary_triangles"] = int(cells.associated.sum())
    stats["boundary_vertex_slots"] = cells.eligible
    stats["triangles"] = len(cells.tri)
    return cells, stats, {k: np.concatenate(v) for k, v in budget.items()}


def measure(bay, coast, order, groups, qgoal):
    meshB, stats, a = bay
    meshC, off, c = coast
    result = {"bay": stats, "coast": off}
    errors = np.zeros(len(qgoal), bool)
    for k in a:
        inlet = aggregate(-a[k][:, meshB.edges["delta"]], groups, qgoal.shape[1])
        rx = -c[k][:, meshC.edges["bay"]]
        tx = a[k][:, meshB.edges["coast"]][:, order]
        outlet = c[k][:, meshC.edges["open"]].sum(1)
        record = {}
        for key, delta, target in (
            ("inlet", inlet - qgoal, qgoal),
            ("bay_net", tx.sum(1) - qgoal.sum(1), qgoal.sum(1)),
            ("seam", rx - tx, tx),
            ("outlet", outlet - qgoal.sum(1), qgoal.sum(1)),
            ("bay_wall", a[k][:, meshB.wall], 0.0),
            ("coast_wall", c[k][:, meshC.wall], 0.0),
        ):
            miss = (abs(delta) > 0.01 + 2e-6 * abs(target)).reshape(len(delta), -1).any(axis=1)
            record[key] = {**stat(delta), "failed_hours": int(miss.sum())}
            errors |= miss
        result[k] = record
    result["failed_budget_hours"] = int(errors.sum())
    return result


def main(src, published, n, factory=Cells, cases=CASES):
    ed, _, clocks, _tn, a, b, full, h, x, y = shared_inputs(src)
    changed = Edition(published / "versions/ours")
    ok = np.flatnonzero(windows(full, max(clocks.values()))["forecast"])[:n]
    ts = full[ok]
    require(len(ts) == n, "missing common anchors")
    target = (b - a)[h[ok]]
    order, _ = seam(ed.grid, ed.mesh["coast"], ed.reaches["coast"]["join_correction"]["segment_m"])
    inputs = {}
    for key, edges, base in (("bay", ("delta", "coast"), x), ("coast", ("bay", "open"), y)):
        tc, f = changed.water(key)
        s, _, ix = subset(ts, tc)
        require(np.array_equal(s, ts), "missing delivered day")
        inputs[key] = ed.mesh[key], edges, base[ok], f[ix, :2].astype(float) - base[ok, :2]
    records = {}
    for case in cases:
        bay, coast = [mesh_data(*inputs[k], case, factory) for k in ("bay", "coast")]
        row = measure(bay, coast, order, ed.seg, target)
        records[case] = row
        eligible = True
        for name in ("bay", "coast"):
            m = row[name]
            ratio = m["peak_m_s"] / records["delivered"][name]["peak_m_s"]
            m["peak_ratio"] = ratio
            eligible &= (
                ratio <= 1.01
                and m["integrated_energy_ratio"] <= 1.01
                and m["critical"] == 0
                and m["dry"] == 0
                and m["maximum_interior_change_m_s"] <= 1e-7
                and m["maximum_interior_jump_m_s"] <= 1e-7
                and m["normal_limit_jump_m_s"] <= 1e-7
            )
        row["state_support_pass"] = eligible
        row["both_budget_and_state_pass"] = eligible and row["failed_budget_hours"] == 0
        print(
            case,
            row["failed_budget_hours"],
            row["state_support_pass"],
            *[
                round(row["bay"][k], 6)
                for k in ("peak_ratio", "integrated_energy_ratio", "wall_speed_m_s")
            ],
            flush=True,
        )
    return {"first": utc(ts[0]), "last": utc(ts[-1]), "n": n, "methods": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for field in ("source", "changed", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--steps", type=int, default=336)
    args = parser.parse_args()
    save(args.output, main(args.source, args.changed, args.steps))
