"""Freeze summer 2024 only. Score the other sets on fixed lags."""

import sys

import numpy as np

from qi_data import assemble
from qi_lag import choose, timing
from qi_predict import trace
from qi_score import evaluate
from qi_source import SETS, check, read, save


def gates(primary, stress, dest):
    out = {}
    for mode, v in [("main", primary), *stress.items()]:
        row = v[dest]
        counts = row["support"]
        if mode == "main":
            out["coverage"] = counts["whole_arrival"] >= 0.8 * counts["launches"]
        for horizon in ("arrival", "six", "twelve"):
            if not row[horizon]["n"]:
                out[mode + "_" + horizon] = False
                continue
            a = row[horizon]["scores"]
            err = a["direct"]["rmse"]
            for k in ("hold", "mean", "cycle"):
                base = a[k]["rmse"]
                out[mode + "_" + horizon + "_" + k] = (
                    err < base if mode == "main" else err <= base + 0.05
                )
    if dest == "FRA":
        calls = primary[dest]["early"]["raw"]["scores"]
        for k in ("hold", "mean", "cycle"):
            for what in ("miss", "false"):
                out[k + "_" + what] = calls["direct"][what] <= calls[k][what]
    return {"all": all(out.values()), "tests": out}


def trial(tag):
    main = None
    stresses = {}
    for mode in ("main", "embargo", "civil"):
        h, issues, v, bad, meta = assemble(tag, mode)
        j = np.searchsorted(h, issues)
        assert np.array_equal(h[j], issues)
        if tag == SETS[0] and mode == "main":
            save("choice", {"set": tag, "hours": choose(v)})
        selected = read("choice")
        assert selected["set"] == SETS[0]
        results = {}
        for dest in ("ORF", "FRA"):
            p, support = trace(v, j, mode, dest, selected["hours"])
            results[dest] = evaluate(h, j, v, bad, p, dest) | {"support": support}
        if mode == "main":
            main = results
            save("sites-" + tag, {"issues": issues, "source": meta, **timing(v, bad)})
            save("forecasts-" + tag, main)
        else:
            stresses[mode] = results
    save("stress-" + tag, stresses)
    save("gates-" + tag, {k: gates(main, stresses, k) for k in main})
    print(tag, selected, flush=True)


if __name__ == "__main__":
    (stage,) = sys.argv[1:]
    if stage == "fit":
        check("pre")
        trial(SETS[0])
    elif stage == "evaluate":
        check("chosen")
        for s in SETS[1:]:
            trial(s)
    else:
        raise RuntimeError("unexpected action")
