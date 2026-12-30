"""Exact-clock scoring after the solver exits. No observation enters a restart here."""

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from evaluate import metric
from experiment import ARCHIVE, HOLD, SITES, SKY, TRAVEL, digest, load
from grade import assemble
from memory import readings
from review_joint import BANDS, DAYS, compute


def source(key):
    if key == HOLD:
        return load(SKY / "transfer.json")["extra"]["issues"][key]
    return load(SKY / "local.json")["issues"][key]


def paired_arrays(prior, folder, key, meta, regime):
    old, fields = assemble(prior / "travel" / regime, regime, key)
    audited = load(TRAVEL)[regime][key]
    assert old == audited and old["issue"] == meta["issue"] and old["water"] == meta["water"]
    with np.load(folder / (key + ".npz"), allow_pickle=False) as run:
        assert run["sites"].tolist() == list(SITES)
        times = run["times"]
        assert np.array_equal(times, np.arange(old["issue"] + 900, old["end"] + 900, 900))
        values = {"base": fields["base"], "T": fields["T"], "L": run["L"], "TL": run[regime]}
    assert all(v.shape == (len(times), len(SITES)) and np.isfinite(v).all() for v in values.values())
    return times, values


def score(db, prior, folder, key, regime):
    record = load(folder / (key + ".json"))
    old = source(key)
    issue = record["issue"]
    times, values = paired_arrays(prior, folder, key, record, regime)
    end = min(issue + int(record["full_h"] * 3600), int(times[-1]))
    assert end == issue + int(old["meta"]["supported_h"] * 3600)
    branch = "branches" if key == HOLD else "trial"
    assert old["meta"][branch]["L"]["digest"] == record["L_digest"]
    results = {label: {} for label in BANDS}
    for col, name in enumerate(SITES):
        obs = readings(db, name, issue - 25 * 3600, end)
        prior_obs = max((t for t in obs if t <= issue), default=None)
        dates = np.array([t for t in obs if issue < t <= end], dtype=np.int64)
        if len(dates) < 48:
            continue
        index = np.searchsorted(times, dates)
        np.testing.assert_array_equal(times[index], dates)
        y = np.array([obs[t][0] for t in dates])
        errors = {k: v[index, col].astype(float) - y for k, v in values.items()}
        if prior_obs is not None:
            errors["hold"] = obs[prior_obs][0] - y
        for label, (a, b) in BANDS.items():
            keep = (dates > issue + 3600 * a) & (dates <= issue + 3600 * b)
            if np.any(keep):
                row = results[label][name] = {k: metric(v[keep]) for k, v in errors.items()}
                earlier = old["metrics"][label][name]
                for ref in ("base", "L", "hold"):
                    assert (ref in earlier) == (ref in row)
                    if ref in row:
                        assert row[ref] == earlier[ref]
    for label, rows in results.items():
        assert set(old["metrics"][label]) == set(rows)
    return results


def main(prior, folder, db_path):
    assert digest(db_path) == ARCHIVE
    db = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    cases = {}
    receipts = {}
    try:
        for key in DAYS:
            pair = cases[key] = {}
            for mode in ("eligible", "paired"):
                pair[mode] = score(db, prior, folder, key, mode)
            receipts[key] = load(folder / (key + ".json"))
    finally:
        db.close()
    report = {"verification_sha256": ARCHIVE, "cases": cases, "receipts": receipts}
    report["summary"] = compute(report)
    (folder / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
