"""Online revisions on the original target clock. Never backdate a later arrival."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import PERTURB, changed, clean_check, scheduled
from frontier import STEP, panels
from phase_projection import group
from receipts import save
from warning_clock import LATENCIES, choose, measures, merge

REFERENCE = (
    Path(__file__).resolve().parents[1] / "budget216_misses_20261230" / "results.json"
)
DELAYS = (15, 30, 60, 120)


def revised(initial, latest, future, elapsed, flag, budget):
    """Release a prospective hold update only after the newer measurement arrives."""
    allowed = flag & (elapsed > 0) & (elapsed <= 60 * budget)
    fresh = allowed[:, None] & (future > elapsed[:, None])
    return np.where(fresh, latest[:, None], initial[:, None]), fresh


def evaluate(p, d, ids, multiplier, h, support):
    z = d.front
    use = ids[support["eligibility"][ids]]
    raw = d.value[use]
    tested = raw * multiplier
    positive = changed(d, d.value * multiplier)["relative"][use]
    issue = z.receipt[use]
    clock = (issue - p.base) // STEP + 1
    target = clock[:, None] + np.arange(4 * h)[None, :]
    y = p.x[target]
    ok = np.isfinite(y)
    future = p.stamp(target) - issue[:, None]
    if np.any(future <= 0):
        raise ValueError("Non-prospective target")
    successor = np.minimum(use + 1, len(z.index) - 1)
    elapsed = z.receipt[successor] - issue
    latest = d.value[successor]
    # No successor means zero delay and is never eligible.
    base_error = np.nansum((y - tested[:, None]) ** 2, axis=1)

    def metrics(q, mask=None):
        row = np.nansum((q - y) ** 2, axis=1)
        r = {
            "ss": float(row.sum()),
            "absolute": float(np.nansum(abs(q - y))),
            "wins": int((row < base_error).sum()),
            "losses": int((row > base_error).sum()),
        }
        if mask is not None:
            seen = mask & ok
            active = seen.any(axis=1)
            nudge = seen & (q != tested[:, None])
            r.update(
                decisions=int(active.sum()),
                targets=int(seen.sum()),
                changed=int(nudge.sum()),
                wait_seconds=int(elapsed[active].sum()),
                lead_seconds_lost=int((seen * elapsed[:, None]).sum()),
                original_lead_revised=int(future[seen].sum()),
            )
        return r

    prior = np.where(positive, d.previous[use], tested)
    if not np.isfinite(prior).all():
        raise ArithmeticError("Prior not admitted")
    result = {
        "available": len(ids),
        "tested": len(use),
        "targets": int(ok.sum()),
        "flags": int(positive.sum()),
        "measured_hold": metrics(raw[:, None]),
        "initial": metrics(tested[:, None]),
        "prior": metrics(prior[:, None]),
        "total_lead_seconds": int(future[ok].sum()),
    }
    if not np.isclose(result["measured_hold"]["ss"], support["raw"]["ss"][use].sum()):
        raise ValueError("Changed measured baseline")
    for minutes in DELAYS:
        result[str(minutes)] = metrics(
            *revised(tested, latest, future, elapsed, positive, minutes)
        )
    result["unconditional"] = metrics(
        *revised(tested, latest, future, elapsed, np.ones(len(use), bool), 120)
    )
    return result


def finalize(row):
    if "total_lead_seconds" not in row:
        return {k: finalize(v) for k, v in row.items()}
    n = row["targets"]
    for r in row.values():
        if not isinstance(r, dict):
            continue
        r.update(
            rmse=np.sqrt(r["ss"] / n) if n else None,
            mae=r["absolute"] / n if n else None,
        )
        if "lead_seconds_lost" in r and r["targets"]:
            r["mean_wait_min"] = r["wait_seconds"] / r["decisions"] / 60
            r["lead_remaining_min"] = (
                (r["original_lead_revised"] - r["lead_seconds_lost"])
                / r["targets"]
                / 60
            )
    return row


def assess(results):
    grades = {}
    for k in map(str, DELAYS):
        totals = []
        bad = []
        for c, z in results.items():
            for h, a in z["all"]["ordinary"].items():
                totals.extend(
                    a[k][m] <= 0.90 * a["initial"][m] for m in ("rmse", "mae")
                )
                for label, r in z["group"].items():
                    v = r["ordinary"][h]
                    if v["targets"] and any(
                        v[k][m] > 1.01 * v["initial"][m] + 0.01 for m in ("rmse", "mae")
                    ):
                        bad.append([c, h, label])
        grades[k] = {
            "passes": all(totals) and not bad,
            "group_losses": bad,
            "gains": sum(bool(x) for x in totals),
        }
    return grades


def study(path):
    source = json.loads(REFERENCE.read_bytes())["clock"]
    feed = list(panels(path))
    out = {}
    for name, delay in LATENCIES.items():
        groups = {}
        member = {}
        for p in feed:
            d = choose(p, delay)
            alarms = np.flatnonzero(clean_check(d)["relative"])
            trials = scheduled(p, d.front)
            limits = {h: measures(p, d, h) for h in (1, 24)}
            rows = {
                case: {
                    str(h): evaluate(
                        p, d, alarms if case == "ordinary" else trials, f, h, v
                    )
                    for h, v in limits.items()
                }
                for case, f in {"ordinary": 1.0, **PERTURB}.items()
            }
            groups.setdefault(group(p), []).append(rows)
            member.setdefault(p.site, []).append(rows["ordinary"])
        site = {k: merge(v) for k, v in member.items()}
        for k, r in site.items():
            base = source[name]["sites"][k]
            if (
                r["1"]["available"] != base["hits"]
                or r["1"]["targets"] != base["hour"]["targets"]
                or not np.isclose(
                    r["1"]["initial"]["ss"], base["hour"]["raw_ss"], rtol=1e-8
                )
            ):
                raise ValueError("Ordinary event reference")
        g = {k: merge(v) for k, v in groups.items()}
        out[name] = finalize(
            {"group": g, "all": merge(list(g.values())), "site_ordinary": site}
        )
    return {"clock": out, "gates": assess(out)}


if __name__ == "__main__":
    result = study(sys.argv[1])
    save(result, sys.argv[2])
    print(result["gates"])
    for name, z in result["clock"].items():
        for key, cases in z["all"].items():
            for h, r in cases.items():
                print(
                    name,
                    key,
                    h,
                    r["tested"],
                    r["targets"],
                    r["flags"],
                    [
                        round(float(r[k]["rmse"]), 3)
                        if r[k]["rmse"] is not None
                        else None
                        for k in (
                            "measured_hold",
                            "initial",
                            "prior",
                            "15",
                            "30",
                            "60",
                            "120",
                            "unconditional",
                        )
                    ],
                    r["120"]["targets"],
                    r["120"].get("mean_wait_min"),
                )
