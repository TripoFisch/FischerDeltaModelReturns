"""Reuse the fixed Delta scoring masks and compare to the accepted guarded start."""

import json
import sys
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import numpy as np
import tidal_scores as ts
from replay_tide import CASES, TARGET
from replay_tide import HERE as PREVIOUS

from trial_water import HERE, save

TARGETS = {**TARGET, 404: "Cache Slough at Liberty Island"}
RESISTANCE = ("path", "bend", "constriction")
STORAGE = ("direct", "connected", "travel")


def read(f):
    return json.loads(f.read_bytes())


def get(case, arm):
    base = arm == "prior"
    return np.load(
        (PREVIOUS if base else HERE)
        / (case + "-" + ("margin" if base else arm) + ".npz")
    )


def hydraulics(a):
    with redirect_stdout(StringIO()), patch.object(ts, "save", save):
        ts.hydraulics(a)
    flows = read(HERE / (a + "-flow.json"))
    out = {}
    for ch in (106, 144, 310, 430):
        pairs = [f[str(ch)] for f in flows.values()]

        def med(fn, pairs=pairs):
            return [float(np.median([fn(r[i]) for r in pairs])) for i in (0, 1)]

        rmse = [r[1]["error"]["rmse"] / r[0]["error"]["rmse"] - 1 for r in pairs]
        t = med(lambda x: x["absolute_minutes"])
        out[str(ch)] = {
            "timing_min": t,
            "abs_amp": med(lambda x: abs(x["m2"]["amplitude_error"])),
            "rmse": med(lambda x: x["error"]["rmse"]),
            "wins": sum(x < 0 for x in rmse),
            "worst": max(rmse),
            "safe": max(rmse) <= 0.05 and t[1] - t[0] <= 15.0,
        }
    return out


def summarize(a, d):
    channel = 310 if a in RESISTANCE else 404
    focus = d["targets"][channel]
    rel = np.array(list(focus["whole"].values()))
    week = np.array(list(focus["week2"].values()))
    wins = int((rel[:, 0] < 0).sum())
    med = np.median(rel, axis=0)
    d.update(wins=wins, median_change=med.tolist(), week2=float(np.median(week[:, 0])))
    good = wins > len(rel) / 2
    if a in RESISTANCE + STORAGE:
        d["flow"] = hydraulics(a)
        d["safe_q"] = all(x["safe"] for x in d["flow"].values())
        if a in RESISTANCE:
            f = d["flow"]["310"]
            good = good and f["wins"] > 3 and f["abs_amp"][1] < f["abs_amp"][0]
        else:
            frac = []
            for c in CASES:
                r = read(HERE / (c + "-" + a + ".json"))
                frac.append(r["new_exchange"] / r["old_exchange"] - 1)
            d["prism"] = frac
            good = good and max(*med, d["week2"]) < 0
    else:
        good = good and max(*med, d["week2"]) < 0
        d["safe_q"] = True
    d["passed"] = bool(good and d["safe"] and d["safe_q"])


def run(label, arms):
    scores, tides = {}, {}
    orig = read(PREVIOUS / "safestart-scores.json")
    for c in CASES:
        scores[c], tides[c] = ts.evaluate(c, arms)
        for band, v in scores[c].items():
            for s, r in v.items():
                assert r["prior"] == orig[c][band][s]["margin"]
                assert r["hold"] == orig[c][band][s]["hold"]

    result = {}
    for a in arms:
        d = result[a] = ts.check(scores, tides, a)
        if a != "positions":
            summarize(a, d)
            b = d["bands"]["whole-all"]
            print(
                a,
                d["passed"],
                d["wins"],
                [
                    round(v * 100, 3)
                    for v in (*d["median_change"], d["week2"], b["mean"])
                ],
                b["new"],
                b["worst"],
                sum(
                    len(v["losses"])
                    for k, v in d["bands"].items()
                    if k.endswith("-all")
                ),
                d.get("flow", {}).get("310", ""),
            )
    save(label + "-scores.json", scores)
    save(label + "-effects.json", result)


if __name__ == "__main__":
    with patch.object(ts, "TARGET", TARGETS), patch.object(ts, "get", get):
        run(sys.argv[1], sys.argv[2:])
