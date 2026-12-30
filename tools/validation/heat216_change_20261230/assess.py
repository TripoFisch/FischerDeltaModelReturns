"""Score only matched trajectories, including all original launch and station safeguards."""

import math
from statistics import fmean

from point_stats import ADDED, CLUSTERS, PRIOR, contrast, difference, read, samples

BASE = ("all", "changes")
BANDS = (*BASE, "day_one", "days_2_7", "days_8_14", "day_14")
REPORT = (*BANDS, *(k + "_" + s for k in BASE for s in ("mae", "bias")))
CONTROL = ("physical", "pair")
REFERENCE = (*CONTROL, "rolling", "water", "matched", "hold")


def verify(rec, prior, methods):
    assert set(rec) == set(REPORT)
    for key, row in rec.items():
        if not row:
            assert key == "day_14" and prior[key] is None
            continue
        assert (
            len(row) == len(methods) + 1
            and row[0] > 0
            and all(math.isfinite(x) for x in row)
        )
        if not key.endswith("_bias"):
            assert min(row) >= 0
        if key in prior:
            ref = prior[key]
            assert ref and ref[0] == row[0]
            assert (
                max(abs(a - b) for a, b in zip(row[1 : len(ref)], ref[1:], strict=True))
                < 1e-8
            )
    assert rec["all"][0] == sum(rec[k][0] for k in ("day_one", "days_2_7", "days_8_14"))
    for key in BASE:
        assert rec[key][0] == rec[key + "_mae"][0] == rec[key + "_bias"][0]
        for j in range(1, len(methods) + 1):
            assert abs(rec[key + "_bias"][j]) <= rec[key + "_mae"][j] + 1e-9
            assert rec[key + "_mae"][j] <= rec[key][j] + 1e-9


def study_inputs(src, h):
    data = {"methods": src["methods"], "issues": {}}
    fresh = {s: [] for s in sorted(ADDED)}
    for day, entry in src["issues"].items():
        roster = {}
        for name, clocks in entry["sites"].items():
            r = clocks[h]
            verify(r, PRIOR["issues"][day]["sites"][name][h]["band"], src["methods"])
            if name in ADDED:
                fresh[name].append(r)
            else:
                roster[name.removeprefix("cdec:")] = r
        data["issues"][day] = {"scores": roster}
    extra = {}
    for s, rows in fresh.items():
        extra[s] = {"launches": len(rows)}
        for b in BASE:
            extra[s][b] = {
                "n": sum(r[b][0] for r in rows),
                "scores": {
                    k: fmean(x[b][j] for x in rows)
                    for j, k in enumerate(src["methods"], 1)
                },
            }
    return data, extra


def decision(stats, m):
    prior = (*REFERENCE, m + "_water")
    wins = contrast(stats["all"], m, "hold", m + "_water")
    errors = {b: contrast(stats[b], m, *prior) for b in (*BASE, "days_8_14")}
    omissions = {b: contrast(stats[b], m, *CONTROL) for b in BASE}
    compare = {b: {key: difference(stats[b], m, key) for key in CONTROL} for b in BASE}
    checks = {
        "launches": wins["dates"] >= 5,
        "sites": wins["stations"] * 2 > len(stats["all"]["site"]),
    }
    for b in BASE:
        checks[b] = errors[b]["mean"] < 0
        checks[b + "_omit"] = (
            max(omissions[b]["date_omission"], omissions[b]["site_omission"]) < 0
        )
        checks[b + "_range"] = max(v["central_95"][1] for v in compare[b].values()) < 0
    checks["week"] = errors["days_8_14"]["mean"] < 0
    return {
        "wins": wins,
        "checks": checks,
        "errors": errors,
        "omissions": omissions,
        "uncertainty": compare,
        "passes": all(checks.values()),
    }


def summarize(folder, name, modes):
    src = read(folder, name)
    assert list(modes) == src["candidates"]
    assert src["methods"] == PRIOR["methods"] + [
        x for v in modes for x in (v, v + "_water")
    ]
    result = {}
    for h in ("0", "4"):
        data, extra = study_inputs(src, h)
        output = result[h] = {"new": extra}
        for group in CLUSTERS:
            trials = {b: samples(data, group, b) for b in REPORT}
            output[group] = {
                "bands": {
                    b: {"n": r["n"], "scores": r["mean"]} for b, r in trials.items()
                },
                "site": {b: trials[b]["site"] for b in BASE},
                "launch": {b: trials[b]["launch"] for b in BASE},
                "tests": {m: decision(trials, m) for m in modes},
            }
    result["passes"] = {
        m: all(result[h][g]["tests"][m]["passes"] for h in ("0", "4") for g in CLUSTERS)
        for m in modes
    }
    return result
