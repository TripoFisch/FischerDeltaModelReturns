"""Keep the measured-boundary analysis distinct from forecast comparisons."""

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from branches import KEYS, ORIG, PULSE, connect, load, readings
from check_cases import CONTROL, SITES, check, digest, evaluate, events, level_errors
from local_exchange import MODES


def baseline(day, root):
    meta = load(PULSE / "pulses.json")[day]
    path = root / "heatrenewal" / (day + "-C.npz")
    assert digest(path) == meta["hashes"]["base"]
    with np.load(root / "heatevents" / "combined" / (day + ".npz")) as f:
        a = {k: f[k] for k in (*CONTROL, "times", "sites")}
    np.testing.assert_array_equal(a["base"], check(path, a["times"]))
    issue = meta["meta"]["issue"]
    np.testing.assert_array_equal(a["times"], issue + np.arange(1, len(a["times"]) + 1) * 900)
    return path, a, meta["meta"]


def effect(path, a, info, folder):
    target = folder / path.name
    rec = load(target.with_suffix(".json"))
    assert (
        rec["water"] == info["water"]
        and rec["issue"] == info["issue"]
        and rec["budget"]["relative_error"] < 1.0e-7
    )
    assert rec["array"] == digest(target)
    with np.load(path) as old, np.load(target) as new:
        np.testing.assert_array_equal(old["warm"], new["warm"])
    return check(target, a["times"]) - a["base"], {"hash": rec["array"], "budget": rec["budget"]}


def study(day, root, out, modes):
    path, a, meta = baseline(day, root)
    n = int(meta["supported_h"] * 4)
    runs = {}
    ledgers = {}
    for mode in modes:
        runs[mode], ledgers[mode] = effect(path, a, meta, out / mode)
        ledgers[mode]["source"] = load(out / mode / (day + "-forcing.json"))
    rec = {k: meta[k] for k in ("issue", "water", "supported_h", "full_h", "cycle", "driver_sha256")}
    rec["ledgers"] = ledgers
    return path, a, n, runs, rec


def interaction(arms, n, first, second, combined):
    leftover = (arms[combined] - arms[first] - arms[second])[:n]
    return {s: events.rms(leftover[:, j]) for j, s in enumerate(SITES)}


def rivers(root, db, out):
    earlier = load(ORIG / "retrospective.json")
    rows = {}
    for day in KEYS:
        path, a, n, arms, rec = study(day, root, out, ("vernalis", "both"))
        previous = earlier[day]
        arms["sac"], check_old = effect(path, a, rec, root / "heatorigins" / "daily")
        assert check_old["hash"] == previous["ledger"]["daily"]["hash"]
        t = a["times"][:n]
        rec.update(sites={}, interaction=interaction(arms, n, "sac", "vernalis", "both"))
        with closing(connect(db)) as conn:
            for j, s in enumerate(SITES):
                if s not in previous["sites"]:
                    continue
                source = readings(conn, s, rec["issue"] + 1, int(t[-1]))
                truth = np.array([source.get(u, (np.nan, None))[0] for u in t])
                r = level_errors(a, truth, np.isfinite(truth), j, {k: v[:n] for k, v in arms.items()})
                assert r["n"] == previous["sites"][s]["n"]
                for k in ("base", "pair"):
                    assert r[k]["original"] == previous["sites"][s][k]["original"]
                    assert r[k]["sac"] == previous["sites"][s][k]["daily"]
                rec["sites"][s] = r
        rows[day] = rec
    (out / "rivers.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")


def exchange(root, db, out):
    path = out / "point"
    path.mkdir(exist_ok=True)
    trials = (*MODES, *(k + "_solver" for k in MODES))
    for day in KEYS:
        _, a, n, arms, rec = study(day, root, out, MODES)
        rec["interaction"] = interaction(arms, n, "store", "banks", "combined")
        handoff = np.minimum((a["times"] - rec["issue"]) / 90000, 1.0)
        for k, diff in arms.items():
            a[k] = a["pair"] + diff * handoff[:, None]
            a[k + "_solver"] = a["base"] + diff
        np.savez(path / (day + ".npz"), **a)
        (path / (day + ".json")).write_text(json.dumps(rec, allow_nan=False) + "\n")
    evaluate(
        path,
        db,
        out,
        "levels",
        load(ORIG / "levels.json"),
        CONTROL,
        trials,
        ("average", "coherence", "residual", "pair"),
    )
    events.run(
        root,
        db,
        out,
        study="levels",
        name="changes",
        folder="point",
        modes=("fallback", "base", "hold", "residual", "pair", *trials),
    )


if __name__ == "__main__":
    {"rivers": rivers, "exchange": exchange}[sys.argv[1]](*map(Path, sys.argv[2:]))
