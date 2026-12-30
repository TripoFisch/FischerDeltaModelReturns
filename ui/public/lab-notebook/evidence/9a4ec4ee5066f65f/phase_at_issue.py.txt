"""Prior-cycle movements at the measurement time projected from one receipt only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from context_flow import WIDTH, first, local, recent
from frontier import STEP, panels
from receipts import save
from source_case import epoch
from warning_clock import LATENCIES, choose, measures, merge, tallies

CONTROL = (
    Path(__file__).resolve().parents[1] / "budget216_context_20261230" / "results.json"
)
CLOCKS = {"day": 96.0, "half": 149 / 3, "full": 298 / 3}
FREEPORT = "11447650"


def classify(changes, jump):
    usable = np.isfinite(changes)
    if jump == 0:
        raise ValueError("No current jump")
    ratio = changes / jump
    matches = usable & (ratio >= 0.5) & (ratio <= 2.0)
    return {
        "usable": int(usable.sum()),
        "agree": int(matches.sum()),
        "last": bool(matches[0]),
        "repeat": bool(usable.sum() >= 2 and 2 * matches.sum() > usable.sum()),
    }


def episode(p, d, j, cycle):
    receipt_at = d.front.receipt[j]
    a = d.front.available
    measured = p.stamp(d.front.index[j])
    shift = np.rint(np.arange(1, 5) * cycle).astype(int) * STEP
    limits = np.full(len(shift), receipt_at)

    def asof(v):
        q = recent(p, a, v, limits)
        return np.where(v <= receipt_at, q, np.nan)

    earlier = asof(measured - shift)
    before = asof(measured - shift - WIDTH)
    changes = earlier - before
    jump = d.value[j] - d.previous[j]
    alert = classify(changes, jump)
    target = np.arange(1, 5) + (receipt_at - p.base) // STEP
    predicted = np.full(4, d.value[j])
    adjusted = np.zeros(4, bool)
    for i, pos in enumerate(target):
        dif = asof(p.stamp(pos) - shift) - earlier
        ok = np.isfinite(dif)
        if alert["repeat"] and ok.sum() >= 2:
            predicted[i] += np.median(dif[ok])
            adjusted[i] = True
    support = {
        "movement": [x if np.isfinite(x) else None for x in changes],
        "current": jump,
        "reading": epoch(int(measured)),
        "reported": epoch(int(receipt_at)),
    }
    return alert, predicted, adjusted, target, support


def compare(p, d, j, cycle, eligible):
    alert, f, adjusted, target, context = episode(p, d, j, cycle)
    row = {
        "episode": 1,
        "matched_last": int(alert["last"]),
        "matched_many": int(alert["repeat"]),
        "eligible_many": int(alert["usable"] >= 2),
        "targets": 0,
        "changed": 0,
        "ss": 0.0,
        "abs": 0.0,
        "raw_ss": 0.0,
        "raw_abs": 0.0,
        "tested": 0,
        "wins": 0,
        "losses": 0,
    }
    if eligible:
        y = p.x[target]
        ok = np.isfinite(y)
        err, old = f[ok] - y[ok], d.value[j] - y[ok]
        x = float(err @ err)
        b = float(old @ old)
        row.update(
            targets=int(ok.sum()),
            changed=int((ok & adjusted).sum()),
            ss=x,
            abs=float(np.sum(abs(err))),
            raw_ss=b,
            raw_abs=float(np.sum(abs(old))),
            tested=1,
            wins=int(x < b),
            losses=int(x > b),
        )
    return row, {"scores": row, "support": context, "movement": alert}


def aggregate(records):
    q = merge(records)
    if q.get("targets", 0):
        for k in ("", "raw_"):
            q[k + "rmse"] = np.sqrt(q[k + "ss"] / q["targets"])
            q[k + "mae"] = q[k + "abs"] / q["targets"]
    return q


def study(path):
    ref = json.loads(CONTROL.read_bytes())
    feed = list(panels(path))
    result = {}
    for label, delay in LATENCIES.items():
        clock = ref["clocks"][label]["three_hours"]
        observed = {
            u: {r["t"]: r["category"] for r in clock["events"][name]}
            for u, name in ref["primary"].items()
        }
        recovered = {u: [] for u in observed}
        examples = {k: {} for k in CLOCKS}
        scores = {k: {} for k in CLOCKS}
        raw_1h = []
        for p in feed:
            if p.site not in observed:
                continue
            d, _, flags = local(p, choose(p, delay), "three_hours")
            z = d.front
            select = first(z.receipt, flags)
            m = measures(p, d, 1)
            raw_1h.append(tallies(m, select, False))
            for j in np.flatnonzero(select):
                t = epoch(int(p.stamp(z.index[j])))
                recovered[p.site].append(t)
                for k, cycle in CLOCKS.items():
                    row, proof = compare(p, d, j, cycle, m["eligibility"][j])
                    proof["upstream"] = observed[p.site][t]
                    scores[k].setdefault(p.site, []).append(row)
                    examples[k].setdefault(p.site, []).append(proof)
        if any(sorted(recovered[u]) != sorted(observed[u]) for u in observed):
            raise ValueError("Changed event list")
        raw = merge(raw_1h)
        metrics = {}
        for k, by in scores.items():
            individual = {u: aggregate(v) for u, v in by.items()}
            result_all = aggregate([x for v in by.values() for x in v])
            if result_all["targets"] != raw["targets"] or not np.isclose(
                result_all["raw_ss"], raw["raw_ss"]
            ):
                raise ValueError("Reference score drift")
            metrics[k] = {"site": individual, "all": result_all, "record": examples[k]}
        result[label] = metrics
    verdict = {}
    for k in CLOCKS:
        pairs = [c[k]["site"][FREEPORT] for c in result.values()]
        other = [
            v for c in result.values() for u, v in c[k]["site"].items() if u != FREEPORT
        ]
        qualify = (
            all(4 * p["matched_many"] >= 3 * p["episode"] for p in pairs)
            and len(other) == 2
            and all(v["matched_many"] == 0 for v in other)
        )
        energy = all(
            2 * p["wins"] > p["tested"]
            and all(p[x] <= 0.95 * p["raw_" + x] for x in ("rmse", "mae"))
            for p in pairs
        )
        verdict[k] = {
            "support": qualify,
            "predictive": energy
            and all(v["ss"] <= v["raw_ss"] and v["abs"] <= v["raw_abs"] for v in other),
        }
    return {"clock": result, "verdict": verdict}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["verdict"])
    for name, c in obj["clock"].items():
        for k, s in c.items():
            print(
                name,
                k,
                s["site"][FREEPORT],
                [(u, t["matched_many"]) for u, t in s["site"].items() if u != FREEPORT],
            )
