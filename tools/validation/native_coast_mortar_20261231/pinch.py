"""Retain earlier outcomes and identify any strictly additional pressure-driven turn."""

import numpy as np
from cones import solution, summarize
from hourly import populations
from lifting import Lifting, lift
from operators import face_data
from project import Rejected
from receipts import parser, sources
from turn import diagnostics, target

from audit import save, utc


def turns(g, f, F, delta):
    old = f.speed.copy()
    new = (f.x.net + delta) / np.where(f.x.area > 0, f.x.area, 1)
    changes = (abs(old) > 0.1) & (np.sign(old) * new < -1e-9)
    changes[g.pair] = False
    after = F / f.z.area
    extra = (
        ((abs(old[g.pair]) > 0.1) & (np.sign(old[g.pair]) * new[g.pair] < -1e-9))
        | ((abs(f.coast_speed) > 0.1) & (np.sign(f.coast_speed) * after < -1e-9))
    ) & (f.bay * f.coast >= 0)
    changes[g.pair] = extra
    rows = []
    for e in np.flatnonzero(changes):
        start = 0
        for block in g.parts:
            if start <= e < start + len(block.L):
                reach = block.grid
                ids = block.nodes[e - start]
                q = float(f.x.net[e])
                q1 = q + float(delta[e])
                item = {
                    "edge": int(e),
                    "xy_m": reach.xy[ids].mean(0).tolist(),
                    "reach": reach.key,
                    "before_m3_s": q,
                    "after_m3_s": q1,
                    "mag_before_m_s": float(old[e]),
                    "mag_after_m_s": float(new[e]),
                }
                if g.pair.start <= e < g.pair.stop:
                    j = e - g.pair.start
                    item.update(
                        receiver_before_m3_s=float(f.coast[j]),
                        receiver_speed_m_s=float(f.coast_speed[j]),
                    )
                rows.append(item)
            start += len(block.L)
    return rows


def trial(g, f, i, grids, mode):
    F, delta, info = solution(g, f, i, grids, mode)
    q = target(g, f, i, F, 1.0, True)
    result = lift(g, f, i, F, delta, grids, target_override=q) | info | diagnostics(g, f, F, delta)
    events = turns(g, f, F, delta)
    result["screen"] &= bool(result["water"] and (mode != "fixed" or not result["forbidden"]))
    return result | {"at": i, "events": events, "route": mode}, F, delta


def select(g, f, i, grids):
    attempts = []
    for mode in ("fixed", "seam", "all", "quiet"):
        try:
            row, F, delta = trial(g, f, i, grids, mode)
            if row["screen"]:
                return row | {"attempts": attempts}, F, delta
            reason = "physical bounds"
        except Rejected as err:
            reason = str(err)
        attempts.append({"mode": mode, "reason": reason})
    raise Rejected("no acceptable pressure route", attempts)


def run(g, limit=None):
    grids = Lifting(g, False), Lifting(g, True)
    rows = []
    events = []
    for i in range(len(g.clock[:limit])):
        f = face_data(g, i)
        try:
            row, _, _ = select(g, f, i, grids)
            if row["attempts"] or row["events"]:
                events.append(
                    {k: row[k] for k in ("attempts", "events", "route", "at")}
                    | {"utc": utc(g.clock[i])}
                )
        except Rejected as e:
            row = {"at": i, "error": str(e)}
            events.append({"at": i, "attempts": e.certificate, "utc": utc(g.clock[i])})
        rows.append(row)
        if i % 48 == 0 or len(row.get("attempts", [])):
            print(i, row.get("route", row.get("error")), flush=True)
    scores = {k: summarize(part) for k, part in populations(rows, g).items()}
    return dict(**scores, exceptions=events)


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
