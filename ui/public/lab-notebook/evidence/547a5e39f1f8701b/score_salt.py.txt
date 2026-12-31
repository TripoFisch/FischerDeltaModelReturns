"""Evaluate only the forecasts frozen by lock_salt.py on identical station targets."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np
from fdmr_runner import contest
from lock_salt import END, controls, digest

PIN = "9f4f440483231bd60ca0bf8bf913fa7d550fe21fb686c573d6a30612319d321d"
HORIZONS = {"full": 14, "late": 3, "latest": 1}
TRIALS = ("six", "period", "damped", "logarithmic", "tide")
FOCUS = ("OBI", "HOL", "DSJ")


def recover(store, dest):
    seal = json.loads((dest / "seal.json").read_bytes())
    assert digest(dest / "forecast.jsonl") == seal["forecast"] == PIN
    assert digest(dest / "coverage.jsonl") == seal["coverage"]
    frozen = {}
    for line in (dest / "forecast.jsonl").open():
        r = json.loads(line)
        key = (r["issue"], r["source"], r["site"], r["param"], r["field"])
        assert key not in frozen
        r["index"] = {t: i for i, t in enumerate(r["targets"])}
        frozen[key] = r
    matched = contest.prospective_matches(
        store / "ledger/sf-bay-delta.sqlite",
        store / "fdmr.sqlite",
        END,
        "delta",
        maturity_days=1,
    )
    rows = defaultdict(list)
    peer = matched["live"]
    for key, a in matched["live:ours"].items():
        issue, target, location, obs = key
        reach, source, site, param, field, relation, _unit = location
        k = (issue, source, site, param, field)
        b = peer.get(key)
        r = frozen.get(k)
        if r is None or a is None or b is None or reach != "delta" or relation:
            continue
        assert a.cycle.published == b.cycle.published == r["pub"]
        day = (target - r["pub"] - 1) // 86400 + 1
        if not 1 <= day <= HORIZONS[r["block"]]:
            continue
        assert (
            r["pub"] < obs <= END
            and abs(target - obs) <= 1800
            and a.observation == b.observation
        )
        i = r["index"][target]
        assert (
            r["forecast"]["issued"][i] == a.model
            and r["forecast"]["DSM2"][i] == b.model
        )
        errors = {m: v[i] - a.observation for m, v in r["forecast"].items()}
        rows[k].append((day, obs, target, errors))
    sample = []
    gaps = defaultdict(int)
    for k, r in frozen.items():
        if len({v[0] for v in rows[k]}) != HORIZONS[r["block"]]:
            gaps[r["block"]] += 1
            continue
        for day, obs, target, values in rows[k]:
            sample.append((r, day, obs, target, values))
    print("Incomplete gauge starts", dict(gaps))
    return sample


def rms(values):
    return math.sqrt(math.fsum(x * x for x in values) / len(values))


def reproduce(sample):
    matched = defaultdict(list)
    for r, day, obs, target, errors in sample:
        if r["block"] == "full":
            matched[r["param"], r["site"], day].append((r["pub"], obs, errors))
    series = controls()
    for card in series:
        for site, days in card["sites"].items():
            for day, (n, a, lo, hi, b) in enumerate(days, 1):
                rows = matched[card["parameter"], site, day]
                assert len(rows) == n and len({pub for pub, _, _ in rows}) == 24
                for name, expected in (("issued", a), ("DSM2", b)):
                    assert math.isclose(
                        rms([record[name] for _, _, record in rows]),
                        expected,
                        rel_tol=1e-12,
                    )
    assert len(matched) == 350
    return sum(map(len, matched.values()))


def bands(row, day, obs, target):
    block = row["block"]
    yield block
    if block == "full":
        yield f"d{day:02d}"
    if obs == target:
        yield block + "_exact"


def score(sample):
    groups = defaultdict(list)
    for row, day, obs, target, errors in sample:
        views = ["all"]
        if "hold" in errors:
            views.extend(["eligible", row["status"]])
        for window in bands(row, day, obs, target):
            for view in views:
                groups[row["param"], window, view, row["site"]].append(
                    (row["pub"], obs, errors)
                )
    site_rows = []
    by_measure = defaultdict(list)
    for k, points in sorted(groups.items()):
        param, window, view, site = k
        methods = (
            ("issued", "DSM2", *TRIALS)
            if view == "all"
            else ("issued", "DSM2", "hold", *TRIALS)
        )
        for method in methods:
            # Holes in inputs use the issued trajectory, never an after-the-fact fill.
            error = [x.get(method, x["issued"]) for _, _, x in points]
            detail = {
                "quantity": param,
                "window": window,
                "view": view,
                "site": site,
                "method": method,
                "starts": len({p for p, _, _ in points}),
                "supported": len({p for p, _, e in points if method in e}),
                "targets": len({t for _, t, _ in points}),
                "pairs": len(points),
                "rmse": rms(error),
                "mae": float(np.mean(np.abs(error))),
                "bias": float(np.mean(error)),
            }
            by_measure[param, window, view, method].append(detail)
            site_rows.append(detail)
    aggregate = []
    for k, sites in sorted(by_measure.items()):
        quantity, window, view, method = k
        count = sum(x["pairs"] for x in sites)
        result = {
            "quantity": quantity,
            "window": window,
            "view": view,
            "method": method,
            "sites": len(sites),
            "starts": sum(r["starts"] for r in sites),
            "supported": sum(r["supported"] for r in sites),
            "pairs": count,
            "rmse": median(r["rmse"] for r in sites),
            "mae": sum(r["mae"] * r["pairs"] for r in sites) / count,
        }
        for peer in ("issued", "DSM2", "hold", "six"):
            rivals = by_measure.get((quantity, window, view, peer))
            result["wins_" + peer] = None
            result["ties_" + peer] = None
            if rivals:
                assert [(s["site"], s["pairs"]) for s in sites] == [
                    (r["site"], r["pairs"]) for r in rivals
                ]
                result["wins_" + peer] = sum(
                    s["rmse"] < r["rmse"] for s, r in zip(sites, rivals)
                )
                result["ties_" + peer] = sum(
                    s["rmse"] == r["rmse"] for s, r in zip(sites, rivals)
                )
                if peer == "issued":
                    result["over10"] = "|".join(
                        s["site"]
                        for s, r in zip(sites, rivals)
                        if s["rmse"] > 1.1 * r["rmse"]
                    )
        aggregate.append(result)
    return site_rows, aggregate


def gates(rows, summary):
    scores = {(r["quantity"], r["window"], r["view"], r["method"]): r for r in summary}
    points = {
        (r["quantity"], r["site"], r["method"]): r["rmse"]
        for r in rows
        if r["window"] == "full" and r["view"] == "all"
    }
    checks = []
    for q in sorted({k[0] for k in scores}):
        for m in TRIALS:
            result = {"quantity": q, "method": m}
            for block in ("full", "d14", "late", "latest"):
                r = scores[q, block, "all", m]
                for ref in ("issued", "DSM2"):
                    other = scores[q, block, "all", ref]
                    result[block + "_" + ref] = all(
                        r[v] < other[v] for v in ("rmse", "mae")
                    )
                result[block + "_safe"] = not r["over10"]
                cond = scores[q, block, "eligible", m]
                held = scores[q, block, "eligible", "hold"]
                result[block + "_hold"] = all(
                    cond[v] < held[v] for v in ("rmse", "mae")
                )
            result["focus"] = (
                all(points[q, s, m] < points[q, s, "issued"] for s in FOCUS)
                if q == "specific_conductance"
                else None
            )
            result["passes"] = all(v for v in result.values() if isinstance(v, bool))
            checks.append(result)
    return checks


def save(p, rows):
    with p.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    sample = recover(args.store, args.dest)
    print("Verified pairs", reproduce(sample))
    rows, summary = score(sample)
    checks = gates(rows, summary)
    save(args.dest / "checks.csv", checks)
    save(args.dest / "summary.csv", summary)
    save(
        args.dest / "stations.csv",
        [
            r
            for r in rows
            if r["view"] in ("all", "eligible", "older")
            and r["window"] in ("full", "d14", "late", "latest", "d01", "full_exact")
        ],
    )
    print(len(rows), len(summary))


if __name__ == "__main__":
    main()
