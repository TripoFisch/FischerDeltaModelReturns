"""Keep retrospective heat attribution quarantined from all forecast scores."""

import json
import sys
from contextlib import closing
from pathlib import Path

import events
import numpy as np
from memory import digest
from origin import DIAGNOSTIC, FORECAST, KEYS, PREVIOUS, PULSE, connect, load, readings
from projection import evaluate
from report import CONTROL, SITES, check, kernel

PAIRED = (*CONTROL, "anchor", "share")
TRIALS = ("share_exact", "anchor_exact", "share_solver", "anchor_solver")


def reviewed_inputs(root, out, day, modes):
    earlier = load(PULSE / "pulses.json")[day]
    meta = earlier["meta"]
    n = int(meta["supported_h"] * 4)
    control = root / "heatrenewal" / (day + "-C.npz")
    assert digest(control) == earlier["hashes"]["base"]
    with np.load(root / "heatevents" / "combined" / (day + ".npz")) as f:
        a = {k: f[k] for k in (*CONTROL, "times", "sites")}
    times = a["times"]
    np.testing.assert_array_equal(times, meta["issue"] + np.arange(1, len(times) + 1) * 900)
    np.testing.assert_array_equal(a["base"], check(control, times))
    records = {}
    changes = {}
    for mode in modes:
        path = out / mode / control.name
        receipt = load(path.with_suffix(".json"))
        info = load(out / mode / (day + "-heat.json"))
        assert digest(path) == receipt["array"]
        assert info["issue"] == receipt["issue"] == meta["issue"]
        assert info["water"] == receipt["water"] == meta["water"]
        with np.load(path) as sim, np.load(control) as old:
            np.testing.assert_array_equal(sim["warm"], old["warm"])
        records[mode] = {"heat": info, "budget": receipt["budget"], "hash": receipt["array"]}
        changes[mode] = check(path, times) - a["base"]
    pulse = []
    for mode in ("warm", "cold"):
        path = root / "heatpulses" / mode / control.name
        assert digest(path) == earlier["hashes"][mode]
        pulse.append(check(path, times))
    signal = 0.5 * (pulse[0] - pulse[1])
    return a, signal, changes, records, n, earlier


def level_errors(a, truth, keep, j, effects):
    n = int(keep.sum())
    result = {"n": n}
    if n == 0:
        return result
    for key in ("base", "pair"):
        err = (a[key][: len(keep), j].astype(float) - truth)[keep]
        result[key] = {"original": events.rms(err)}
        for label, diff in effects.items():
            result[key][label] = events.rms(err + diff[keep, j])
    return result


def diagnosis(root, db, out):
    references = load(PULSE / "attribution.json")
    controls = load(PREVIOUS / "levels.json")
    results = {}
    for day in KEYS:
        a, response, delta, ledger, n, pulse = reviewed_inputs(root, out, day, DIAGNOSTIC)
        prior = references[day]
        daily = delta["daily"][:n]
        fine = delta["subdaily"][:n]
        proxy = kernel(response[:n], [r["delta"] or 0.0 for r in prior["days"]])
        effects = {"daily": daily, "subdaily": fine, "opposite": -daily, "shifted": proxy}
        issue = pulse["meta"]["issue"]
        t = a["times"][:n]
        record = {"issue": issue, "ledger": ledger, "sites": {}, "travel": {}, "error": {}}
        with closing(connect(db)) as conn:
            for j, s in enumerate(SITES):
                record["error"][s] = {
                    "shifted": events.rms((proxy - daily)[:, j]),
                    "timing": events.rms((fine - daily)[:, j]),
                }
                if s not in controls["issues"][day]["metrics"]["all"]:
                    continue
                observed = readings(conn, s, issue + 1, int(t[-1]))
                truth = np.array([observed.get(v, (np.nan, None))[0] for v in t])
                keep = np.isfinite(truth)
                r = level_errors(a, truth, keep, j, effects)
                record["sites"][s] = r
                for key in ("base", "pair"):
                    saved = controls["issues"][day]["metrics"]["all"][s][key]
                    assert r["n"] == saved["n"] and abs(saved["rmse"] - r[key]["original"]) < 1e-10
                if s != "RVB":
                    continue
                lead = (t - issue) / 3600
                timing = pulse["response"][s]["heat"]
                for label, mask in (
                    ("all", keep),
                    ("before", keep & (lead < timing["first"])),
                    ("late", keep & (lead >= timing["peak_hour"])),
                ):
                    rec = level_errors(a, truth, mask, j, effects)
                    assert rec["n"] == prior[label]["n"]
                    for key in ("base", "pair"):
                        assert abs(rec[key]["shifted"] - prior[label][key]["residual"]) < 1e-10
                    record["travel"][label] = rec
        results[day] = record
        print(day, record["travel"]["all"]["pair"], record["error"]["RVB"])
    (out / "retrospective.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


def forecast(root, db, out):
    prior = load(PREVIOUS / "levels.json")
    fresh = out / "point"
    fresh.mkdir(exist_ok=True)
    for day in KEYS:
        a, response, delta, ledger, n, pulse = reviewed_inputs(root, out, day, FORECAST)
        info = {k: pulse["meta"][k] for k in ("issue", "water", "supported_h", "full_h")}
        source = load(PREVIOUS / "supply.json")["starts"][day]
        assert source["issue"] == info["issue"] and source["weather"] == pulse["meta"]["driver_sha256"]
        info.update(ledger=ledger, approximation={})
        fade = np.minimum((a["times"] - info["issue"]) / 90000, 1.0)[:, None]
        for mode, diff in delta.items():
            daily = (
                source["delta"]["anchor"]
                if mode == "anchor"
                else load(PREVIOUS / "mix.json")[day]["delta"]["share"]
            )
            approx = kernel(response, daily)
            a[mode] = a["pair"] + fade * approx
            a[mode + "_exact"] = a["pair"] + fade * diff
            a[mode + "_solver"] = a["base"] + diff
            info["approximation"][mode] = {s: events.rms((approx - diff)[:n, j]) for j, s in enumerate(SITES)}
        np.savez(fresh / (day + ".npz"), **a)
        (fresh / (day + ".json")).write_text(json.dumps(info, allow_nan=False) + "\n")
    evaluate(fresh, db, out, "levels", prior, PAIRED, TRIALS, ("average", "coherence", "residual", "pair"))
    events.run(
        root,
        db,
        out,
        study="levels",
        name="changes",
        folder="point",
        modes=("fallback", "base", "hold", "residual", "pair", "anchor", "share", *TRIALS),
    )


if __name__ == "__main__":
    action = {"diagnosis": diagnosis, "forecast": forecast}[sys.argv[1]]
    action(*map(Path, sys.argv[2:]))
