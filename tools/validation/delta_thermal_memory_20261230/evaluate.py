"""Score only spatially held stations, with no forecast-row imputation."""

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from memory import ARCHIVE, DAY, GROUPS, REF, SITES, STEP, digest, readings

WINDOWS = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
VARIABLES = ("base", "A", "B", "C")
REGIONS = {"west": GROUPS[0], "east": GROUPS[1]}
SEGMENTS = {"days_1_3": (0, 3), "days_4_7": (3, 7), "days_8_14": (7, 14)}


def metric(err):
    if not len(err):
        raise ValueError("Empty score")
    return {
        "n": len(err),
        "rmse": float(np.sqrt(np.mean(err**2))),
        "mae": float(np.mean(abs(err))),
        "bias": float(np.mean(err)),
    }


def records(db, folder, key, published, variables=VARIABLES):
    meta = json.loads((folder / (key + ".json")).read_bytes())
    origin = meta["issue"]
    with np.load(folder / (key + ".npz"), allow_pickle=False) as f:
        times = f["times"]
        assert np.array_equal(times, np.arange(origin + STEP, meta["end"] + STEP, STEP))
        assert f["sites"].tolist() == list(SITES)
        preds = {k: f[k] for k in variables}
    result = {"stations": {}, "missing": {}, "pairs_sha256": digest(folder / (key + ".npz"))}
    for col, site in enumerate(SITES):
        samples = readings(db, site, origin - 25 * 3600, meta["end"])
        prior = max((t for t in samples if t <= origin), default=None)
        dates = np.array([t for t in samples if t > origin], dtype=np.int64)
        if len(dates) < 48:
            result["missing"][site] = len(dates)
            continue
        index = np.searchsorted(times, dates)
        assert np.array_equal(times[index], dates)
        truth = np.array([samples[t][0] for t in dates])
        errs = {mode: a[index, col].astype(float) - truth for mode, a in preds.items()}
        if prior is not None:
            errs["hold"] = samples[prior][0] - truth
        if not all(np.isfinite(e).all() for e in errs.values()):
            raise ValueError("Nonfinite replay")
        d = result["stations"][site] = {"prior": prior, "all": {}, "parts": {}}
        for mode, err in errs.items():
            d["all"][mode] = metric(err)
        old = published["by_issue"][key]["temperature"]["scores"]["A"]["stations"][site]
        assert old["n"] == len(dates) and abs(old["rmse"] - d["all"]["base"]["rmse"]) < 1e-8
        for name, (i, j) in SEGMENTS.items():
            keep = ((dates - origin) > i * DAY) & ((dates - origin) <= j * DAY)
            if np.any(keep):
                d["parts"][name] = {k: metric(v[keep]) for k, v in errs.items()}
    if len(result["stations"]) < 3:
        raise ValueError("Insufficient measurements")
    return result


def mean(values):
    vals = list(values)
    if not vals:
        raise ValueError("Empty score")
    return float(np.mean(vals))


def summary(issues, variables=VARIABLES, reference="base"):
    groups = {k: v["stations"] for k, v in issues.items()}

    def avg(site_metrics, keys=variables):
        return {mode: mean(rec[mode]["rmse"] for rec in site_metrics) for mode in keys}

    def across(match):
        site_sets = [match(m) for m in groups.values()]
        means = [avg(subset) for subset in site_sets if subset]
        return {k: mean(rec[k] for rec in means) for k in variables}

    windows = {key: avg([v["all"] for v in g.values()]) for key, g in groups.items()}
    common = [[d["all"] for d in g.values() if "hold" in d["all"]] for g in groups.values()]
    shared = [avg(g, (*variables, "hold")) for g in common if g]
    records = [d["all"] for g in groups.values() for d in g.values()]
    pooled = {}
    for k in variables:
        n = sum(d[k]["n"] for d in records)
        pooled[k] = {
            "n": n,
            "rmse": (sum(d[k]["rmse"] ** 2 * d[k]["n"] for d in records) / n) ** 0.5,
            "bias": sum(d[k]["bias"] * d[k]["n"] for d in records) / n,
        }
    equal = {k: mean(v[k] for v in windows.values()) for k in variables}
    by_site = {s: avg([g[s]["all"] for g in groups.values() if s in g]) for s in SITES}
    regions = {
        r: across(lambda g, loc=loc: [d["all"] for s, d in g.items() if s in loc])
        for r, loc in REGIONS.items()
    }
    segments = {
        k: across(lambda g, k=k: [d["parts"][k] for d in g.values() if k in d["parts"]]) for k in SEGMENTS
    }
    loo = {d: {k: mean(v[k] for t, v in windows.items() if d != t) for k in variables} for d in windows}
    checks = {}
    for mode in variables[1:]:
        if mode == reference:
            continue
        wins = [k for k, v in windows.items() if v[mode] < v[reference]]
        ratios = {s: v[mode] / v[reference] for s, v in by_site.items()}
        both = all(v[mode] < v[reference] for v in regions.values())
        stable = all(v[mode] < v[reference] for v in loo.values())
        passes = (
            len(windows) == 6
            and len(wins) >= 4
            and len(set(wins) - {"11-19"}) >= 3
            and equal[mode] < equal[reference]
            and both
            and stable
            and max(ratios.values()) <= 1.05
        )
        checks[mode] = {
            "wins": wins,
            "ratios": ratios,
            "both_regional_means": both,
            "leave_one_stable": stable,
            "meets_all": passes,
            "registered_primary": mode == variables[1],
        }
    return {
        "equal": equal,
        "windows": windows,
        "pooled": pooled,
        "site": by_site,
        "shared": {k: mean(v[k] for v in shared) for k in [*variables, "hold"]},
        "shared_n": sum(d["hold"]["n"] for subset in common for d in subset),
        "segments": segments,
        "regional": regions,
        "omitted": loo,
        "checks": checks,
    }


def score(folder, db_path, variables=VARIABLES):
    if digest(db_path) != ARCHIVE:
        raise ValueError("Unexpected archive")
    db = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    baseline = json.loads(REF.with_name("mixture.json").read_bytes())
    try:
        cases = {key: records(db, folder, key, baseline, variables) for key in WINDOWS}
    finally:
        db.close()
    return {
        "summary": summary(cases, variables),
        "by_issue": cases,
        "archive_sha256": ARCHIVE,
        "baseline_sha256": digest(REF),
    }


if __name__ == "__main__":
    if sys.argv[-1] == "--network":
        sys.argv.pop()
        VARIABLES = ("base", "D", "E", "F")
    print(json.dumps(score(*map(Path, sys.argv[1:]), variables=VARIABLES), indent=2, allow_nan=False))
