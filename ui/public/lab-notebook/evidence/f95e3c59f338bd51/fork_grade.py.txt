"""Common samples for archived DSM2, archived Sturgeon, response and time hold."""
import json
import sys
from pathlib import Path

import numpy as np

from fork_project import digest, DATES, SITES, OLD


def observe(records, t):
    launch = t[0] - 900
    before = records[(records[:, 0] <= launch) & (records[:, 0] >= launch - 21600)]
    assert np.all(np.diff(records[:, 0]) > 0)
    timely = before[(before[:, 2] > 0) & (before[:, 2] <= launch)]
    lookup = dict(records[:, :2])
    assert len(lookup) == len(records)
    y = np.array([lookup.get(k, np.nan) for k in t])
    hold = None
    info = {"matches": int(np.isfinite(y).sum())}
    if len(before):
        when, hold, fetched = before[-1]
        info.update(held_age_s=int(launch - when), receipt_by_issue=bool(0 < fetched <= launch))
    received = None
    if len(timely):
        when, received, _ = timely[-1]
        info["receipt_hold_age_s"] = int(launch - when)
    return y, hold, received, info


def score(target, methods, stage):
    result = {}
    paired = np.isfinite(target)
    for vals in methods.values():
        paired &= np.isfinite(vals)
    offsets = {m: (v[paired] - target[paired]).mean() if stage and paired.any() else 0.
               for m, v in methods.items()}
    for band, ix in [("all", slice(None)), ("week1", slice(0, 672)), ("week2", slice(672, None))]:
        y = target[ix]
        support = paired[ix]
        row = result[band] = {"n": int(support.sum()), "models": {}}
        if not support.any():
            continue
        for name, model in methods.items():
            current = model[ix][support]
            e = current - y[support]
            bias = float(e.mean())
            e -= offsets[name]
            row["models"][name] = {"bias": bias, "sse": float(e @ e), "absolute": float(abs(e).sum()),
                "wrong": None if stage else int(np.sum(np.sign(current) != np.sign(y[support])))}
    result["covered"] = result["all"]["n"] >= 1008 and all(result[w]["n"] for w in ("week1", "week2"))
    return result


def run(folder, extra=()):
    sensors = OLD / "seasonbend-sensors.npz"
    sha = json.loads(sensors.with_suffix(".json").read_bytes())["hashes"][sensors.name]
    assert digest(sensors) == sha
    cases = {}
    with np.load(sensors, allow_pickle=False) as history:
        for case in DATES.values():
            names = ("base", "shear", "dsm", "earlier", *extra)
            row = cases[case] = json.loads((folder / (case + ".json")).read_text())
            with np.load(folder / (case + ".npz"), allow_pickle=False) as f:
                t = f["t"]
                for k, field in enumerate(("discharge", "gage_height")):
                    triples = {}
                    panel = row[field] = {}
                    for j, station in enumerate(SITES):
                        y, hold, received, detail = observe(history[case + "_" + station + "_" + field], t)
                        models = {mode: f[mode][:, j, k] for mode in names}
                        if hold is not None:
                            models["hold"] = np.full(len(t), hold)
                        if received is not None:
                            models["received"] = np.full(len(t), received)
                        triples[station] = (y, models)
                        panel[station] = {**detail, **score(y, models, k == 1)}
                    if k == 0:
                        group = [triples[s] for s in ("SUT", "SSS", "SDC")]
                        combined = {m: sum(r[m] for _, r in group) for m in group[0][1]
                                    if all(m in r for _, r in group)}
                        panel["sum"] = score(sum(y for y, _ in group), combined, False)
    return {"sensors_sha256": sha, "cases": cases}


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=1, allow_nan=False))
