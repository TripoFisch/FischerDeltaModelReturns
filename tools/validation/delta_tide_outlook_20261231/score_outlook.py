"""Evaluate one incomplete publication day and thirteen later days, with no substitution."""

import argparse
import json
import math
import time
from collections import defaultdict
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from statistics import median

import numpy as np
from fdmr_runner import contest, ledger
from seal_outlook import (
    DAY,
    GROUPS,
    HERE,
    NOON,
    ORIGIN,
    PUB,
    SHA,
    STOP,
    UNITS,
    need,
    sha,
)


def check(predictions, cutoff, now):
    rec = json.loads((HERE / "lock.json").read_bytes())
    need(
        PUB < rec["locked"] < NOON < cutoff <= now and cutoff % 43200 == 0,
        "invalid scoring time",
    )
    need(
        rec["source"] == SHA and sha(predictions) == rec["forecast"], "forecast changed"
    )
    for p in ("score_outlook.py", "seal_outlook.py", "plan.md"):
        need(sha(HERE / p) == rec["code"][p], "study changed")
    payload = json.loads(predictions.read_bytes())
    for k, v in {
        "issue": ORIGIN,
        "published": PUB,
        "after": NOON,
        "through": STOP,
    }.items():
        need(rec[k] == payload[k] == v, "inconsistent clocks")
    return payload["rows"]


def match(axis, times, measured, cutoff):
    """No samples from the elapsed morning, including near the edge of the tolerance."""
    end = min(STOP, cutoff)
    good = (times > NOON) & (times <= end) & np.isfinite(measured)
    t = times[good]
    y = measured[good]
    need(np.all(np.diff(t) > 0), "ambiguous gauge time")
    chosen = {}
    for i, target in enumerate(axis):
        if not NOON < target <= end:
            continue
        j = ledger._nearest(t, target)
        if j is None:
            continue
        obs = int(t[j])
        pair = (abs(obs - target), target, i, float(y[j]))
        need(pair[0] <= 1800, "excessive time error")
        chosen[obs] = min(chosen.get(obs, pair), pair)
    return chosen


def evaluate(rows, source, cutoff):
    errors = defaultdict(list)
    coverage = []
    for row in rows:
        key = row["source"], row["site"], row["param"]
        q = key[2]
        gauge = "/".join(key[:2])
        unit = source.unit(*key)
        if unit is None:
            paired = {}
        else:
            need(unit == UNITS[q], "observation units changed")
            _, ts, x = ledger._readings(source, *key, None, NOON, min(cutoff, STOP))
            paired = match(row["targets"], ts, x, cutoff)
        leads = set()
        for gap, target, i, obs in paired.values():
            day = (target - PUB - 1) // DAY + 1
            need(1 <= day <= 14, "invalid lead day")
            leads.add(day)
            labels = ["elapsed", f"d{day:02d}"]
            if day >= 2:
                labels.append("later")
                if gap == 0:
                    labels.append("exact")
            for method, values in row["forecasts"].items():
                for w in labels:
                    errors[q, w, gauge, method].append(values[i] - obs)
        due = {d for d in range(1, 15) if PUB + d * DAY <= cutoff}
        coverage.append(
            {
                "quantity": q,
                "gauge": gauge,
                "matched": len(paired),
                "days": sorted(leads),
                "missingFinishedDays": sorted(due - leads),
            }
        )
    return errors, coverage


def calculate(errors):
    station = []
    groups = defaultdict(dict)
    for (q, w, g, m), vec in sorted(errors.items()):
        n = len(vec)
        r = {
            "n": n,
            "rmse": math.sqrt(math.fsum(e * e for e in vec) / n),
            "mae": math.fsum(map(abs, vec)) / n,
            "bias": math.fsum(vec) / n,
        }
        station.append(dict(quantity=q, window=w, gauge=g, method=m, **r))
        groups[q, w, m][g] = r
    pooled = {}
    for key, values in groups.items():
        n = sum(v["n"] for v in values.values())
        pooled[key] = {
            "n": n,
            "stations": len(values),
            "rmse": median(v["rmse"] for v in values.values()),
            "mae": math.fsum(v["mae"] * v["n"] for v in values.values()) / n,
        }
    network = [
        dict(quantity=q, window=w, method=m, **values)
        for (q, w, m), values in sorted(pooled.items())
    ]
    return station, network, pooled, groups


def gates(q, coverage, cutoff, pooled, groups):
    eligible = [r for r in coverage if r["quantity"] == q]
    sites = {r["gauge"] for r in eligible}
    out = {
        "mature": cutoff >= STOP,
        "population": len(sites) >= 0.8 * GROUPS[q],
        "complete": bool(sites)
        and all(set(range(2, 15)) <= set(r["days"]) for r in eligible),
    }
    for w in ("later", "d14", "exact"):
        k = (q, w, "combined")
        g = groups.get(k, {})
        out[w + "_supported"] = bool(sites) and set(g) == sites
        for ref in ("issued", "DSM2", "damped", "hold"):
            key = q, w, ref
            support = out[w + "_supported"] and set(groups.get(key, {})) == sites
            if w == "exact":
                out[w + "_" + ref] = (
                    support and pooled[k]["rmse"] <= pooled[key]["rmse"]
                )
            else:
                out[w + "_" + ref] = support and all(
                    pooled[k][v] < pooled[key][v] for v in ("rmse", "mae")
                )
        if w != "exact":
            out[w + "_won"] = (
                out[w + "_supported"]
                and sum(
                    v["rmse"] < groups[q, w, "DSM2"][s]["rmse"] for s, v in g.items()
                )
                > len(sites) / 2
            )
            out[w + "_guard"] = out[w + "_supported"] and all(
                v["rmse"] <= 1.1 * groups[q, w, "issued"][s]["rmse"]
                for s, v in g.items()
            )
    out["qualifies"] = all(out.values())
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("predictions", type=Path)
    p.add_argument("observations", type=Path)
    p.add_argument("through", help="completed UTC half day, YYYY-MM-DDTHH:00:00Z")
    p.add_argument("result", type=Path)
    opt = p.parse_args()
    cutoff = int(
        datetime.strptime(opt.through, "%Y-%m-%dT%H:00:00Z")
        .replace(tzinfo=UTC)
        .timestamp()
    )
    rows = check(opt.predictions, cutoff, int(time.time()))
    with closing(contest._read_only(opt.observations)) as db:
        errors, coverage = evaluate(rows, contest._Observations(db), cutoff)
    stations, network, pooled, groups = calculate(errors)
    report = {
        "cutoff": cutoff,
        "partialFirstDay": True,
        "observations": sha(opt.observations),
        "coverage": coverage,
        "checks": {q: gates(q, coverage, cutoff, pooled, groups) for q in GROUPS},
        "stations": stations,
        "network": network,
    }
    with opt.result.open("x", encoding="utf8") as f:
        json.dump(report, f, allow_nan=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
