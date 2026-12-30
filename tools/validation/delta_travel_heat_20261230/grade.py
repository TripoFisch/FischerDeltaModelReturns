"""Score frozen temperature arrays. Keep measurements out of initialization."""

import json
import sqlite3
import sys
from pathlib import Path
from statistics import mean

import numpy as np
from evaluate import WINDOWS, metric
from memory import ARCHIVE, DAY, SITES, STEP, digest, readings
from network import FOLDS
from replay import ALL, GATED, HOLD, MODES, SEPTEMBER

REGIMES = ("eligible", "paired")
LEADS = {"day1": (0, 1), "days2_7": (1, 7), "days8_14": (7, 14)}
NEW = ("T", "U", "V")


def load(path):
    return json.loads(path.read_bytes())


def data(folder, key):
    meta = load(folder / (key + ".json"))
    path = folder / (key + ".npz")
    with np.load(path, allow_pickle=False) as saved:
        assert saved["sites"].tolist() == list(SITES)
        assert np.array_equal(saved["times"], np.arange(meta["issue"] + STEP, meta["end"] + STEP, STEP))
        arrays = {k: saved[k] for k in MODES}
    meta["arrays_sha256"] = [digest(path)]
    return meta, arrays


def assemble(folder, regime, key):
    """Two workers solve disjoint September folds. Verify both controls before stitching."""
    parts = [key]
    if key == HOLD:
        parts = [key + "a"] if regime == "eligible" else [key + "a", key + "b"]
    meta, arrays = data(folder, parts[0])
    for other in parts[1:]:
        more, cols = data(folder, other)
        for field in ("issue", "end", "forcing", "water", "control_hash", "donors"):
            assert meta[field] == more[field]
        np.testing.assert_array_equal(arrays["base"], cols["base"])
        for mode, check in more["budgets"].items():
            if mode in meta["budgets"]:
                assert mode in ("base", "warm") and meta["budgets"][mode] == check
            else:
                meta["budgets"][mode] = check
        for i, fold in more["groups"].items():
            assert i not in meta["groups"]
            meta["groups"][i] = fold
            for site in fold["targets"]:
                c = SITES.index(site)
                for k in MODES:
                    np.testing.assert_array_equal(arrays[k][:, c], arrays["base"][:, c])
                    arrays[k][:, c] = cols[k][:, c]
        meta["arrays_sha256"] += more["arrays_sha256"]
    expected = FOLDS if regime == "paired" else (SITES,)
    assert len(meta["groups"]) == len(expected)
    usable = {k for k, v in meta["donors"].items() if "difference" in v}
    assert all(
        meta["issue"] - 25 * 3600 <= meta["donors"][s]["first"] <= meta["donors"][s]["last"] <= meta["issue"]
        for s in usable
    )
    for i, targets in enumerate(expected):
        fold = meta["groups"][str(i)]
        assert tuple(fold["targets"]) == tuple(targets)
        assert set(fold["sources"]) == (usable - set(targets) if regime == "paired" else usable)
        assert set(fold["modes"]) == set(MODES[1:] if key == HOLD else NEW)
    return meta, arrays


def expected_scores(regime, key):
    if key == HOLD:
        prior = load(SEPTEMBER)["runs"]
        return {
            name: {
                "base": r,
                **({"hold": prior["hold"]["all"][name]} if name in prior["hold"]["all"] else {}),
            }
            for name, r in prior["control"]["all"].items()
        }
    record = (load(GATED)["by_issue"] if regime == "paired" else load(ALL)["verification"])[key]
    return {
        n: {k: s["all"][k] for k in ("base", "D", "E", "hold") if k in s["all"]}
        for n, s in record["stations"].items()
    }


def observe(db, regime, key, meta, arrays):
    truth = expected_scores(regime, key)
    issue = meta["issue"]
    result = {"stations": {}, "missing": {}}
    for j, name in enumerate(SITES):
        samples = readings(db, name, issue - 25 * 3600, meta["end"])
        before = max((t for t in samples if t <= issue), default=None)
        stamps = np.array([t for t in samples if t > issue], dtype=np.int64)
        if len(stamps) < 48:
            result["missing"][name] = len(stamps)
            continue
        elapsed = stamps - issue
        assert np.all(elapsed % STEP == 0) and elapsed.min() >= STEP and elapsed.max() <= 14 * DAY
        y = np.array([samples[t][0] for t in stamps])
        errors = {k: a[elapsed // STEP - 1, j].astype(float) - y for k, a in arrays.items()}
        if before is not None:
            errors["hold"] = samples[before][0] - y
        assert all(np.isfinite(v).all() for v in errors.values())
        record = result["stations"][name] = {
            "prior": before,
            "all": {k: metric(v) for k, v in errors.items()},
        }
        assert ("hold" in truth[name]) == (before is not None)
        for mode, old in truth[name].items():
            assert old["n"] == len(stamps) and abs(record["all"][mode]["rmse"] - old["rmse"]) < 1e-8
        for lead, (start, end) in LEADS.items():
            keep = (elapsed > start * DAY) & (elapsed <= end * DAY)
            if np.any(keep):
                record[lead] = {k: metric(v[keep]) for k, v in errors.items()}
    assert set(result["stations"]) == set(truth) and len(truth) >= 3
    return result


def balanced(cases, lead="all", common=False, station=None):
    rows = []
    for day in cases.values():
        stations = [
            s[lead]
            for k, s in day["stations"].items()
            if lead in s and (station is None or station == k) and (not common or "hold" in s[lead])
        ]
        if stations:
            rows.append(stations)
    if not rows:
        return {}
    modes = (*MODES, "hold") if common else MODES
    return {m: mean(mean(s[m]["rmse"] for s in day) for day in rows) for m in modes}


def summarize(cases):
    rows = [r["all"] for day in cases.values() for r in day["stations"].values()]
    n = sum(s["base"]["n"] for s in rows)
    return {
        "n": n,
        "common_n": sum(s["hold"]["n"] for s in rows if "hold" in s),
        "by_lead": {label: balanced(cases, label) for label in ("all", *LEADS)},
        "common": {label: balanced(cases, label, True) for label in ("all", *LEADS)},
        "stations": {s: balanced(cases, station=s) for s in SITES},
        "window": {k: balanced({k: d}) for k, d in cases.items()},
        "pooled_bias": {m: sum(s[m]["bias"] * s[m]["n"] for s in rows) / n for m in MODES},
    }


def checks(report, mode):
    outcome = {}
    for regime in REGIMES:
        data = report[regime]
        dev = data["development"]
        extra = data["september"]
        tests = dev["window"]
        wins = [k for k, v in tests.items() if v[mode] < v["base"]]
        worst_site = max(row[mode] / row["base"] for row in dev["stations"].values())
        worst_lead = max(row[mode] / row["base"] for row in dev["by_lead"].values())
        omit = {k: mean(v[mode] - v["base"] for d, v in tests.items() if d != k) for k in tests}
        mean_ok = dev["by_lead"]["all"][mode] < dev["by_lead"]["all"]["base"]
        independent = extra["by_lead"]["all"][mode] < extra["by_lead"]["all"]["base"]
        passed = mean_ok and len(wins) >= 4 and max(omit.values()) < 0 and max(worst_site, worst_lead) <= 1.05
        outcome[regime] = {
            "wins": wins,
            "max_site_ratio": worst_site,
            "max_lead_ratio": worst_lead,
            "omitted_mean_difference": omit,
            "development": passed,
            "september": independent,
        }
    river = report["paired"]["development"]["stations"]["RVB"]
    others = report["paired"]["development"]["by_lead"]["all"]
    extra = report["paired"]["september"]["stations"]["RVB"]
    live = report["eligible"]["development"]["by_lead"]["all"]
    parts = {
        "both": all(outcome[k]["development"] and outcome[k]["september"] for k in REGIMES),
        "rio_vs_D": river[mode] < river["D"],
        "paired_vs_E": others[mode] <= others["E"],
        "september_rio": extra[mode] <= 1.05 * extra["base"] if extra else None,
    }
    return {
        **outcome,
        "parts": parts,
        "eligible_matches_D": live[mode] <= live["D"],
        "primary": mode == "T",
        "meets_all": all(parts.values()),
    }


def receipts(records):
    paths = 0
    skipped = []
    relative = []
    for regime, items in records.items():
        for day, meta in items.items():
            relative.extend(v["relative_error"] for v in meta["budgets"].values())
            for i, fold in meta["groups"].items():
                for k, m in fold["modes"].items():
                    if "skipped" in m:
                        skipped.append([regime, day, i, k, m["skipped"]])
                    else:
                        paths += 1
                        relative.extend([m["restart_relative"], m["relative_update_error"]])
                        assert m["peak"] <= 3.0
    assert max(relative) < 1e-7
    return {"pathways": paths, "skipped": skipped, "max_relative": max(relative)}


def score(root, path, september_only=False):
    assert digest(path) == ARCHIVE
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    report = {}
    audit = {}
    try:
        for regime in REGIMES:
            rows = report[regime] = {"cases": {}}
            records = audit[regime] = {}
            for key in (HOLD,) if september_only else (*WINDOWS, HOLD):
                meta, arrays = assemble(root / regime, regime, key)
                records[key] = meta
                rows["cases"][key] = observe(db, regime, key, meta, arrays)
            rows["september"] = summarize({HOLD: rows["cases"][HOLD]})
            if not september_only:
                rows["development"] = summarize({k: rows["cases"][k] for k in WINDOWS})
                assert rows["development"]["n"] == 43219
    finally:
        db.close()
    audit["summary"] = receipts(audit)
    if not september_only:
        report["checks"] = {k: checks(report, k) for k in NEW}
    report["hashes"] = {p.name: digest(p) for p in (ALL, GATED, SEPTEMBER)}
    report["hashes"]["observations"] = ARCHIVE
    return report, audit


if __name__ == "__main__":
    root = Path(sys.argv[1])
    report, audit = score(root, Path(sys.argv[2]), "--september" in sys.argv)
    prefix = "extra-" if "--september" in sys.argv else ""
    for name, obj in [("scores", report), ("audit", audit)]:
        (root / (prefix + name + ".json")).write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    print(audit["summary"])
    for scenario in REGIMES:
        for group in ("september", "development"):
            if group in report[scenario]:
                output = report[scenario][group]
                print(
                    scenario,
                    group,
                    output["n"],
                    output["by_lead"]["all"],
                    output["common"]["all"],
                    output["stations"]["RVB"],
                )
    for mode, row in report.get("checks", {}).items():
        print(mode, row["meets_all"], row["parts"], row["eligible_matches_D"])
