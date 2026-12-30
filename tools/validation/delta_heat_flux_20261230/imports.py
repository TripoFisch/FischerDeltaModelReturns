"""Volume-weighted scoring on exact measured quarters, never a source replacement."""

import json
import re
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from check_imports import HERE, summarize, verify
from inflow import DT, HOUR, PAST, meteorology, metric
from measure import connect
from memory import readings
from rhythm import NAMES, predict
from trace_heat import KEYS, load


def quarters(discharge):
    """Count receiving intervals separately. Never cancel simultaneous withdrawal."""
    assert discharge.ndim == 2 and np.isfinite(discharge).all()
    q = np.maximum(discharge, 0.0).sum(axis=1, dtype=float)
    return q.reshape(-1, 3).sum(axis=1) * 300.0


def volumes(g, w, clock, t, groups):
    start = np.searchsorted(clock, t[0] - DT)
    end = np.searchsorted(clock, t[-1])
    np.testing.assert_array_equal(clock[start + 3 : end + 1 : 3], t)
    assert g.dt == 300 and clock[start] == t[0] - 900
    use = slice(start + 1, end + 1)
    ports = {k: [] for k in groups}
    # Same named-port priority as operated_quality.forcing.
    rules = [(k, re.compile(p)) for k, patterns in groups.items() for p in patterns if p != "*"]
    (fallback,) = [k for k, patterns in groups.items() if "*" in patterns]
    for col, name in enumerate(g.qext_names):
        group = next((k for k, p in rules if p.fullmatch(name)), fallback)
        ports[group].append(col)
    result = {k: quarters(w.qext[use][:, indices]) for k, indices in ports.items()}
    (stage,) = g.net.boundary_nodes
    assert not np.any((g.qext_at == stage) & ~g.qext_pool)
    assert not any(node == stage for _, node in g.net.openings)
    up = np.asarray(g.net.up) == stage
    dn = np.asarray(g.net.down) == stage
    # A prescribed ocean node with a single connection in this grid.
    assert up.sum() + dn.sum() == 1
    sea = np.column_stack((w.flow[use][:, up, 0], -w.flow[use][:, dn, 1]))
    result["sea"] += quarters(sea)
    return result


def measure(v, diff):
    assert len(v) == len(diff) and np.all(v > 0) and np.isfinite(diff).all()
    return {
        "bias": float(np.average(diff, weights=v)),
        "rmse": float(np.sqrt(np.average(diff * diff, weights=v))),
    }


def evaluate(day, work, root, db, old, meta, transform=None):
    _, water, cfg, data, g, w, _, clock = load(day, work, root / "season" / "09-18")
    assert water == meta["water"] and data["issue"] == meta["issue"]
    cfg = cfg["temperature"]
    origin = data["issue"]
    t, ix, weather = meteorology(data, root, day, meta, cfg["scalars"])
    times = t[PAST:]
    volume = volumes(g, w, clock, times, cfg["inflows"])
    scores = {}
    for b in cfg["water"]:
        k, site = b["name"], b["site"]
        assert b["source"] == "cdec" and b["parameter"] == "water_temperature"
        baseline = np.asarray(data["temperature"][k], float)[ix[PAST:]]
        assert np.all(baseline == baseline[0])
        prior = readings(db, site, t[0], origin)
        pred, info = predict(t, weather, prior, float(baseline[0]))
        assert info == old[k]["info"]
        v = volume[k]
        hist = sorted(prior)
        age = (origin - hist[-1]) / HOUR if hist else None
        if transform is not None:
            candidates, applied = transform(t, prior, float(baseline[0]), info)
        obs = readings(db, site, origin + 1, times[-1])
        stamps = np.asarray(sorted(obs), dtype=int)
        rows = np.searchsorted(times, stamps)
        np.testing.assert_array_equal(times[rows], stamps)
        truth = np.array([obs[u][0] for u in stamps])
        err = {m: pred[rows, j] - truth for j, m in enumerate(NAMES[:4])}
        if hist:
            err["last"] = prior[hist[-1]][0] - truth
        result = scores[k] = {
            "site": site,
            "n": len(stamps),
            "age_h": age,
            "positive": int((v[rows] > 0).sum()),
            "all_m3": float(v.sum()),
            "observed_m3": float(v[rows].sum()),
            "prior_n": len(hist),
            "late_retrievals": sum(int(x is None or x > origin) for _, x in prior.values()),
            "scores": {},
        }
        if transform is not None:
            result["applied"] = applied
            for m, vv in candidates.items():
                err[m] = vv[rows] - truth
        if len(stamps) >= 48:
            for m in NAMES[:4]:
                assert metric(err[m]) == old[k]["scores"]["all"][m]
        if not hist:
            continue
        for name, keep in (
            ("all", v[rows] > 0),
            ("first", (v[rows] > 0) & (stamps <= origin + 168 * HOUR)),
            ("second", (v[rows] > 0) & (stamps > origin + 168 * HOUR)),
        ):
            if keep.sum() < 48:
                continue
            weights = v[rows][keep]
            result["scores"][name] = {
                "n": int(keep.sum()),
                "m3": float(weights.sum()),
                "errors": {m: measure(weights, d[keep]) for m, d in err.items()},
            }
    return {"issue": origin, "water": water, "end": int(times[-1]), "inputs": scores}


def run(work, root, archive, folder):
    old = json.loads((HERE.parent / "delta_temp_cycles_20261230/rhythm.json").read_bytes())["records"]
    ref = json.loads((HERE.parent / "delta_temp_transfer_20261230/aligned.json").read_bytes())["issues"]
    with closing(connect(archive)) as db:
        rows = {day: evaluate(day, work, root, db, old[day], ref[day]["meta"]) for day in KEYS}
    d = {"records": rows, "summary": summarize(rows)}
    verify(d)
    (folder / "imports.json").write_text(json.dumps(d, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
