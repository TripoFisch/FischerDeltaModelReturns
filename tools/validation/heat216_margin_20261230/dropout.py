"""Leave stations out of the peer pool and recalculate the retained forecasts."""

import sys
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
from attribution import NAMES, panel, predict, water
from coherent import DAY, prior
from inputs import KEYS, SITES, database, load, readings, save
from judge import pool
from kinship import window
from score import errors, features

# Protocol consumed dynamically by score.forecast.
__all__ = ["NAMES", "panel", "predict"]
BANDS = ("all", "days_8_14", "mae", "change")
LABELS = ("pair", "hold", "plain", "weighted", "suppress")


def removed(p, peers, mask, central, weights, scale, i):
    idx = np.flatnonzero(~np.isin(peers, mask))
    # The own station is never a donor. A masked peer cannot enter the estimate.
    if len(idx) < 3:
        return p, p
    merged = central[:, peers[idx]]
    w = weights[:, idx]
    m = merged.mean(axis=1)
    pooled = np.divide(
        (merged * w).sum(axis=1),
        w.sum(axis=1),
        out=central[:, i].copy(),
        where=w.sum(axis=1) > 0,
    )
    return p + scale * (m - central[:, i]), p + scale * (pooled - central[:, i])


def site_results(out, db, key, conditions, points):
    source = out / "matched"
    rec = load(source / (key + ".json"))
    with np.load(source / (key + ".npz")) as f:
        d = {k: f[k] for k in f.files}
    t = d["clock"][7 * DAY :]
    issue = int(rec["issue"])
    z = water(key, source, rec, t, d)["sources"]
    s = -0.5 * np.expm1(-np.maximum(np.arange(1, len(t) + 1) / DAY - 1, 0.0))
    for i, site in enumerate(SITES):
        x = features(d, i)
        if x is None:
            continue
        x.update(panel(d["past"], d["depth"][: 7 * DAY], d["pair"], d["base"], i))
        peers, _, n = prior(x["panel"], i)
        assert n >= 400 and i not in peers
        w = window(np.minimum(z[:, peers], z[:, i : i + 1]).sum(axis=2)) ** 2
        a = x["pair"]
        variants = {
            mask: removed(a, peers, mask, x["slow"], w, s, i) for mask in conditions
        }
        catalog = readings(db, site, t[0], t[-1])
        if len(catalog) < 48:
            continue
        values = np.array([catalog.get(int(u), (np.nan,))[0] for u in t])
        for mask, (plain, weighted) in variants.items():
            score = {
                k: errors(p, values, t, issue, False)
                for k, p in (("plain", plain), ("weighted", weighted))
            }
            before = next(
                r["scores"] for r in points if r["site"] == site and r["start"] == key
            )
            if not mask:
                assert (
                    before["plain"] == score["plain"]
                    and before["weighted"] == score["weighted"]
                )
            for k in ("pair", "hold"):
                score[k] = before[k]
            score["suppress"] = (
                before["pair"] if mask or len(peers) != 5 else score["plain"]
            )
            conditions[mask].append(
                {
                    "start": key,
                    "site": site,
                    "scores": score,
                    "active": len(set(peers) - set(mask)) >= 3,
                }
            )


def summarize(rows):
    agg, d, _ = pool(rows)
    levels = {k: [agg[k][q] for q in BANDS] for k in LABELS}
    tests = {}
    for m in ("plain", "weighted", "suppress"):
        gain = [v["pair"]["all"] - v[m]["all"] for v in d.values()]
        omission = min((sum(gain) - v) / (len(gain) - 1) for v in gain)
        ok = all(
            agg[m][q] < agg[k][q]
            for k in ("pair", "hold")
            for q in ("all", "days_8_14")
        )
        tests[m] = {
            "dates": gain,
            "min_gain_after_omission": omission,
            "passed": bool(
                ok and omission > 0 and agg[m]["change"] <= agg["pair"]["change"]
            ),
        }
    return {
        "values": levels,
        "tests": tests,
        "cases": len(rows),
        "eligible": sum(v["active"] for v in rows),
        "support": sum(r["scores"]["pair"][0] for r in rows),
    }


def run(out, archive):
    points = load(out / "dropout.json")["rows"]
    db = database(archive)
    states = {m: [] for n in range(4) for m in combinations(range(6), n)}
    try:
        for d in KEYS:
            site_results(out, db, d, states, points)
    finally:
        db.close()
    result = {"fields": BANDS, "starts": KEYS, "retained": {}, "all_sites": {}}
    for m, rows in states.items():
        label = " ".join(SITES[i] for i in m) if m else "none"
        excluded = {SITES[i] for i in m}
        result["retained"][label] = summarize(
            [r for r in rows if r["site"] not in excluded]
        )
        if len(m) == 1:
            result["all_sites"][label] = summarize(rows)
    save(out / "outages.json", result)
    for mode in ("retained", "all_sites"):
        for label, row in result[mode].items():
            if len(label.split()) != 1:
                continue
            fmt = {m: round(row["values"][m][0], 6) for m in LABELS}
            print(mode, label, fmt, row["tests"]["plain"]["passed"])
    for n in (1, 2, 3):
        rows = [
            r
            for mask, r in result["retained"].items()
            if len(mask.split()) == n and mask != "none"
        ]
        for m in ("plain", "weighted"):
            gain = [r["values"]["pair"][0] - r["values"][m][0] for r in rows]
            print(
                n,
                m,
                sum(r["tests"][m]["passed"] for r in rows),
                min(gain),
                mean(gain),
                max(gain),
            )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
