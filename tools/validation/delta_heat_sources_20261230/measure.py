"""Match measured water independently of every warmup, on the same quarter hours."""

import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from exposure import EXTRA
from memory import ARCHIVE, STEP, digest, readings
from review import ROOT, analyze, load, review
from warmup import ARMS, KEYS, SITES


def observations(t, values):
    assert len(t) == 100 and np.all(np.diff(t) == STEP)
    idx = np.array([j for j, x in enumerate(t) if x in values], dtype=int)
    obs = np.array([values[t[j]][0] for j in idx], dtype=float)
    return idx, obs


def metrics(series, site, window, indices, y):
    assert len(y) == len(indices) and len(y) >= 75
    out = {"n": len(y), "bias": {}, "rmse": {}}
    for arm, a in series.items():
        e = a[window, site][indices].astype(float) - y
        out["bias"][arm] = float(np.mean(e))
        out["rmse"][arm] = float(np.sqrt(np.mean(e * e)))
    return out


def frame(folder, day, db, with_air=True):
    meta = load(folder / (day + ".json"))
    series = {}
    record = {"meta": meta, "counts": {}, "paired": {}}
    t = np.arange(meta["start"], meta["issue"] + STEP, STEP)
    for suffix, arms in (("", ARMS), ("-air", EXTRA)):
        if suffix and not with_air:
            continue
        info = load(folder / (day + suffix + ".json"))
        if suffix:
            record["exposure"] = info
        path = folder / (day + suffix + ".npz")
        assert info["arrays"] == digest(path)
        with np.load(path, allow_pickle=False) as file:
            np.testing.assert_array_equal(file["times"], t)
            assert tuple(file["sites"]) == tuple(SITES)
            for m in arms:
                a = file[m]
                assert a.shape == (len(t), len(SITES)) and np.isfinite(a).all()
                series[m] = a
    old = load(ROOT.parent / "delta_heat_regions_20261230/results.json")["water"]["issues"][day]
    for j, site in enumerate(SITES):
        obs = readings(db, site, t[0], t[-1])
        early = slice(0, 100)
        late = slice(-100, None)
        i, a = observations(t[early], obs)
        k, b = observations(t[late], obs)
        record["counts"][site] = [len(a), len(b)]
        if min(len(a), len(b)) < 75:
            continue
        record["paired"][site] = {
            "initial_bias": float(meta["initial"] - np.mean(a)),
            "observed_change": float(np.mean(b) - np.mean(a)),
            "early": metrics(series, j, early, i, a),
            "late": metrics(series, j, late, k, b),
            "hour_1": old["metrics"]["hour_1"].get(site, {}).get("L"),
        }
    return record


def connect(path):
    assert digest(path) == ARCHIVE
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    return sqlite3.connect(uri, uri=True)


def run(folder, archive):
    with closing(connect(archive)) as db:
        records = {d: frame(folder, d, db) for d in KEYS}
    result = {"archive": ARCHIVE, "records": records, "summary": analyze(records)}
    review(result)
    (folder / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
