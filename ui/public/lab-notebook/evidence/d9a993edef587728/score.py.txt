"""Estimate retrospective, strictly time-matched error against six measured water temperatures."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from read_thermometers import END, ISSUE, SITES, STEP, digest

ORIGINAL = "c45671c5261f46848532fbc204d33b6093c4b8b8e4b47a4cbd0994a21b08e58d"
EXTRACT = "64fad132a262bd659d4019af92d82e6f7099dd18ccb180a75c5c7cb9dc0c3b9e"


GRID = "4e93cfac0d09b58231d4500ae47b43432031f1cc7f649b905f2c0f5a7922481b"


def check_mapping(mapping):
    canonical = json.dumps(mapping, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != GRID:
        raise ValueError("Unexpected model grid")


def load_pairs(series, ids, readings, *, candidate=False):
    if digest(readings) != EXTRACT:
        raise ValueError("Unexpected observations")
    mapping = json.loads(ids.read_text())
    check_mapping(mapping)
    with np.load(series, allow_pickle=False) as f:
        t = f['times']
        values = f['channels']
    sha = hashlib.sha256(values.astype("<f4").tobytes()).hexdigest()
    if not candidate and sha != ORIGINAL:
        raise ValueError("Unexpected baseline")
    if not np.array_equal(t, np.arange(1794470400, END+1, STEP)) or values.shape != (t.size, len(mapping)):
        raise ValueError("Model clock or dimensions changed")
    with readings.open() as f:
        data = list(csv.DictReader(f))
    outputs = {}
    for site, cid in SITES.items():
        if mapping.count(cid) != 1:
            raise ValueError(f"Missing or duplicated location {site}")
        col = mapping.index(cid)
        rows = [r for r in data if r["site"] == site]
        base = [r for r in rows if ISSUE-25*3600 <= int(r["t"]) <= ISSUE]
        if not base:
            raise ValueError(f"No prior measurement at {site}")
        prior = max(base, key=lambda r: int(r['t']))
        target = [r for r in rows if ISSUE < int(r['t']) <= END]
        times = np.array([int(r['t']) for r in target])
        k = np.searchsorted(t, times)
        if not np.array_equal(t[k], times) or np.any(np.diff(times) <= 0):
            raise ValueError("Target misalignment")
        if not np.isfinite(values[k, col]).all():
            raise ValueError("Nonfinite model results")
        outputs[site] = {'column': col, 'prior': prior,
                         'pairs': np.column_stack([times, [float(r['value']) for r in target],
                                                   values[k, col], np.full(len(k),float(prior['value']))])}
    return sha, outputs


def metric(a):
    obs, model, held = a[:, 1:].T
    def rmse(x):
        return float(np.sqrt(np.mean(x*x)))
    return dict(n=len(a), cold=int(np.sum(model < obs)), bias=float(np.mean(model-obs)), rmse=rmse(model-obs), held=rmse(held-obs),
                mae=float(np.mean(np.abs(model-obs))), observed=float(np.mean(obs)),
                predicted=float(np.mean(model)), abs_error_p90=float(np.percentile(np.abs(model-obs),90)))


def summarize(sha, tables):
    all_rows = np.concatenate([g["pairs"] for g in tables.values()])
    scores = dict(sha256=sha, pooled=metric(all_rows), stations={})
    for site, g in tables.items():
        scores['stations'][site] = dict(**metric(g["pairs"]), column=g['column'], prior=g['prior'])
    scores['mean_of_station_rmse'] = {k: float(np.mean([g[k] for g in scores['stations'].values()]))
                                      for k in ['rmse', 'held']}
    return scores


if __name__ == "__main__":
    npz, ids, obs = map(Path, sys.argv[1:4])
    sha, tables = load_pairs(npz, ids, obs, candidate="--candidate" in sys.argv[4:])
    print(json.dumps(summarize(sha, tables), indent=2, allow_nan=False))
