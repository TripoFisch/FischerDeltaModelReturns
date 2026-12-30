"""Early network restarts. Do not read later thermometers here."""

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from measure import connect
from memory import SITES, digest, donor, pass_water, readings, snapshot
from network import FOLDS, HISTORY, adjust, anchors_for, connections
from trace_heat import KEYS, load

MODES = ("D", "E")


def run(day, work, root, out, path):
    assert day in KEYS
    case = load(day, work, root / "season" / "09-18")
    _, sha, cfg, data, g, w, _, clock = case
    end = int(np.searchsorted(clock, data["issue"]))
    restart = int(HISTORY / g.dt)
    t0 = int(clock[restart])
    assert clock[end] == data["issue"] and restart % 3 == end % 3 == 0
    assert t0 == clock[0] + 25 * 3600 and clock[end] - t0 > 25 * 3600
    cols = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    ids = [cols[s] for s in SITES]
    ref = json.loads((out / (day + ".json")).read_bytes())
    assert ref["water"] == sha and ref["issue"] == data["issue"]
    past, state, early = pass_water(case, 1, restart)
    after, _, late = pass_water(case, restart, end, snapshot(state))
    observed = clock[: end + 1 : 3]
    with np.load(out / (day + ".npz"), allow_pickle=False) as f:
        np.testing.assert_array_equal(observed, f["times"])
        np.testing.assert_array_equal(np.concatenate((past[:, ids], after[1:, ids])), f["all"])
        original = f["all"][-100:].copy()
    donors = {}
    with closing(connect(path)) as db:
        for s in SITES:
            rows = readings(db, s, int(clock[0]), t0)
            assert all(t <= t0 for t in rows)
            donors[s] = donor(rows, t0, past[:, cols[s]])
    graph = connections(g.net, w, restart)
    record = {
        "water": sha,
        "issue": data["issue"],
        "warm_start": int(clock[0]),
        "restart": t0,
        "first_score": int(observed[-100]),
        "early": early,
        "late": late,
        "donors": donors,
        "folds": [],
    }
    arrays = {"all": original}
    for group, folds in (("available", [()]), ("withheld", FOLDS)):
        for mode in MODES:
            arrays[group + mode] = original.copy()
        for skip in folds:
            targets = tuple(skip) if skip else SITES
            anchors = anchors_for(cols, donors, skip)
            meta = {
                "group": group,
                "targets": targets,
                "donors": [k for k in SITES if k not in skip and "difference" in donors[k]],
                "updates": {},
            }
            record["folds"].append(meta)
            for mode in MODES:
                trial, check = adjust(g.net, state, graph, anchors, mode)
                meta["updates"][mode] = check
                if trial is not None:
                    v, _, budget = pass_water(case, restart, end, trial)
                    check["budget"] = budget
                    for name in targets:
                        arrays[group + mode][:, SITES.index(name)] = v[-100:, cols[name]]
            print(day, group, targets, flush=True)
    target = out / (day + "-early.npz")
    np.savez(target, times=observed[-100:], sites=SITES, **arrays)
    record["arrays"] = digest(target)
    (out / (day + "-early.json")).write_text(json.dumps(record, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
