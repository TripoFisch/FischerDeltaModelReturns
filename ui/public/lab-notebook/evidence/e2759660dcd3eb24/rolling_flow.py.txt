"""Paired future errors for all existing open update clocks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from frontier import panels
from phase_projection import METHODS, WIDTHS, group, predict
from receipts import save
from warning_clock import LATENCIES, measures, merge

REFERENCE = (
    Path(__file__).resolve().parents[1] / "budget216_flags_20261230" / "results.json"
)


def verify(p, fc, h):
    allowed = measures(p, fc.d, h)
    ok = allowed["eligibility"]
    ids = fc.target[ok, : h * 4]
    y = p.x[ids]
    count = int(np.isfinite(y).sum())
    if count != allowed["count"][ok].sum():
        raise ValueError("Target support")
    out = {
        "updates": len(ok),
        "decisions": int(ok.sum()),
        "samples": count,
        "repeated": int(np.sum(ok & fc.recurring)),
        "rare": int(np.sum(ok & fc.recurring & fc.swing)),
    }
    raw = fc.path["raw"][ok, : 4 * h]
    ref = allowed["raw"]["ss"][ok]
    for k, f in fc.path.items():
        q = f[ok, : 4 * h]
        if not np.isfinite(q).all():
            raise ArithmeticError("Bad prediction")
        err = q - y
        ss = np.nansum(err * err, axis=1)
        if k == "raw" and not np.array_equal(ss, ref):
            raise ValueError("Changed hold")
        changed = (q != raw) & np.isfinite(y)
        out[k] = {
            "ss": float(ss.sum()),
            "absolute": float(np.nansum(abs(err))),
            "changed": int(changed.sum()),
            "acted": int(changed.any(axis=1).sum()),
            "wins": int(np.sum(ss < ref)),
            "losses": int(np.sum(ss > ref)),
        }
    return out


def pooled(rows):
    agg = merge(rows)
    for g in agg.values():
        n = g["samples"]
        if not n:
            continue
        for k in METHODS:
            x = g[k]
            x["rmse"] = float(np.sqrt(x["ss"] / n))
            x["mae"] = x["absolute"] / n
    return agg


def grade(results):
    out = {}
    for k in METHODS[1:]:
        gates = {}
        for h in map(str, WIDTHS):
            fails = []
            freeport = True
            for c, z in results.items():
                y = z["group"]["freeport"][h]
                freeport &= all(y[k][a] <= 0.95 * y["raw"][a] for a in ("rmse", "mae"))
                for site, entries in z["station"].items():
                    u = entries[h]
                    if u["samples"] and any(
                        u[k][a] > 1.01 * u["raw"][a] + 0.01 for a in ("rmse", "mae")
                    ):
                        fails.append([c, site])
            wins = sum(
                int(r[h]["samples"] > 0 and r[h][k]["rmse"] < r[h]["raw"]["rmse"])
                for r in results["uniform_15m"]["by_start"]["freeport"].values()
            )
            gates[h] = {
                "fails": fails,
                "freeport": freeport,
                "starts": wins,
                "pass": freeport and not fails and wins >= 5,
            }
        out[k] = {"leads": gates, "wide": all(v["pass"] for v in gates.values())}
    return out


def study(path):
    reference = json.loads(REFERENCE.read_bytes())["clocks"]
    feed = list(panels(path))
    results = {}
    for c, delay in LATENCIES.items():
        groups = {}
        sites = {}
        dates = {}
        for p in feed:
            fc = predict(p, delay)
            row = {str(h): verify(p, fc, h) for h in WIDTHS}
            groups.setdefault(group(p), []).append(row)
            dates.setdefault(group(p), {}).setdefault(p.day, []).append(row)
            sites.setdefault(p.site, []).append(row)
        stations = {u: pooled(v) for u, v in sites.items()}
        for u, item in stations.items():
            prior = reference[c]["stations"][u]["all"]["hour"]
            if item["1"]["samples"] != prior["targets"] or not np.isclose(
                item["1"]["raw"]["ss"], prior["raw_ss"], rtol=1e-8
            ):
                raise ValueError("Raw reference changed")
        results[c] = {
            "group": {g: pooled(v) for g, v in groups.items()},
            "station": stations,
            "by_start": {
                g: {d: pooled(v) for d, v in by.items()} for g, by in dates.items()
            },
        }
    return {"results": results, "gates": grade(results)}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    for name, data in obj["results"].items():
        for h, r in data["group"]["freeport"].items():
            print(
                name,
                h,
                r["decisions"],
                r["repeated"],
                r["rare"],
                [
                    (
                        k,
                        round(r[k]["rmse"], 3),
                        round(r[k]["mae"], 3),
                        r[k]["wins"],
                        r[k]["losses"],
                    )
                    for k in METHODS
                ],
            )
    print(obj["gates"])
