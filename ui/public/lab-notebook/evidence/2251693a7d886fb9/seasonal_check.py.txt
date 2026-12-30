"""Open 2024 verification only, using the previous issue and daily support."""

import hashlib
import os
from pathlib import Path

import numpy as np
from records import ROOT, load

ENTRY = load(ROOT / "yearinputs.json")
GROUPS = ENTRY["groups"]
NAMES = [s for v in GROUPS.values() for s in v]
BASE = ("hold", "confidence", "short", "direct")
INPUT = ROOT.parent / "bay_hybrid_20261228"
U = Path(os.environ["U"])


def obtain():
    path = U / "season24.npz"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == ENTRY["arrays"]
    with np.load(path, allow_pickle=False) as source:
        x = {k: source[k] for k in source.files}
    assert np.array_equal(x["times"], [r["start"] for r in ENTRY["clocks"]])
    assert x["direct"].shape == x["truth"].shape == (142, 12, 336)
    cfg = load(INPUT / "air-weights.json")["sites"]
    rho = np.array([float(cfg[s]["memory"]) if s in cfg else np.nan for s in NAMES])
    assert np.all((rho[np.isfinite(rho)] > 0) & (rho[np.isfinite(rho)] < 1))
    assert np.all(~x["active"][:, np.isnan(rho)])
    return x, rho


def scores(truth, forecast, methods):
    # Equal weight per observed site and day for daily errors.
    ok = np.isfinite(truth)
    valid = ok.sum(axis=-1)
    mask = valid > 0
    assert np.all(valid[mask] >= 18)
    y = np.array([forecast[k] - truth for k in methods])
    assert np.array_equal(np.isfinite(y), np.broadcast_to(ok, y.shape))
    daily = np.nansum(y, axis=-1)[:, mask] / valid[mask]
    hourly = y[:, ok]
    return {
        "n": int(mask.sum()),
        "hours": int(ok.sum()),
        "rmse": np.sqrt(np.mean(daily**2, axis=1)).tolist(),
        "mae": np.mean(abs(daily), axis=1).tolist(),
        "bias": np.mean(daily, axis=1).tolist(),
        "hourly": np.sqrt(np.mean(hourly**2, axis=1)).tolist(),
    }


def grade(x, proposals, extra, study):
    methods = (*BASE, *proposals)
    shape = (142, 12, 14, 24)
    truth = x["truth"].reshape(shape)
    matrix = {k: (x if k in BASE else proposals)[k].reshape(shape) for k in methods}
    months = (
        x["times"].astype("datetime64[s]").astype("datetime64[M]").astype(int) % 12 + 1
    )
    assert sorted(set(months)) == [7, 8, 9, 10, 11]
    record = {
        "methods": methods,
        "evidence": extra,
        "previous": ENTRY["arrays"],
        "records": {},
    }
    for g, sites in GROUPS.items():
        ix = [NAMES.index(s) for s in sites]
        table = record["records"][g] = {}

        def add(label, origin=slice(None), sub=ix, lead=slice(None), tab=table):
            z = truth[origin][:, sub, lead]
            fc = {name: v[origin][:, sub, lead] for name, v in matrix.items()}
            tab[label] = scores(z, fc, methods)

        add("all")
        add("week2", lead=slice(7, 14))
        add("spaced", origin=slice(0, None, 14))
        for d in range(14):
            add("day" + str(d + 1), lead=slice(d, d + 1))
        for name, j in zip(sites, ix, strict=True):
            add("site_" + name, sub=[j])
            add("except_" + name, sub=[n for n in ix if n != j])
        for m in range(7, 12):
            add("month_" + str(m), origin=months == m)
            add("except_month_" + str(m), origin=months != m)
    import json

    (U / (study + ".json")).write_text(
        json.dumps(record, allow_nan=False, separators=(",", ":")) + "\n"
    )
