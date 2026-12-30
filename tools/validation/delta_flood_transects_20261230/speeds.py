"""Different depth dependence on the two water paths, with fixed beds."""

import sys
from pathlib import Path

import numpy as np
from checksources import SEC, load, save
from evidence import field
from kinetic import report, solve

POWERS = {"u": 1.0, "f": 1.5, "n": 5 / 3}


def fit_path(train, params, j, p):
    z = np.asarray(params["bed"])
    w = np.asarray(params["weights"])

    def terms(h):
        d = np.maximum(h - z, 0.0)
        return float(w @ d**p), float(w @ d), float(w[d > 0].sum())

    scale = np.median([v["parts"][j]["flow"] / terms(v["level"])[0] for v in train])
    assert scale > 0

    def flow(h):
        q, a, b = terms(h)
        return float(q * scale), h, a, b

    return flow, float(scale)


def run(source, target, boundary, cache, out):
    data = field(cache)
    fits = load(SEC, "parallel.json")["paired"]["fits"]
    factors = {}
    for k, r in data.items():
        fold = r["fold"]
        training = [v for v in data.values() if v["fold"] != fold]
        assert k not in fits[fold]["training"]
        trials = {}
        factors[fold] = {}
        for kind in ("smooth", "box"):
            pars = fits[fold]["parameters"][kind]
            laws = [
                {
                    key: fit_path(training, param, j, power)
                    for key, power in POWERS.items()
                }
                for j, param in enumerate(pars)
            ]
            factors[fold][kind] = [
                {key: v[1] for key, v in chan.items()} for chan in laws
            ]
            for main in POWERS:
                for side in POWERS:
                    trial = solve((laws[0][main][0], laws[1][side][0]), r["flow"])
                    if main == side == "n":
                        reference = r["pred"][kind]
                        assert (
                            abs(reference["h"] - trial["h"]) < 1.0e-7
                            and abs(reference["q"][1] - trial["side"]) < 1.0e-7
                        )
                    trials[kind + "_" + main + side] = trial
        ref = r["pred"]["main-open"]
        trials["prior"] = {"h": ref["h"], "main": ref["q"][0], "side": ref["q"][1]}
        r["pred"] = trials
    scores = report(data)
    comparison = {}
    for name in scores["all"]["scores"]:
        if name == "prior":
            continue
        reference = name.split("_")[0] + "_nn"
        comparison[name] = {}
        for group, rows in scores.items():
            result = rows["scores"]
            comparison[name][group] = {
                k: result[name][k]["mae"] - result[reference][k]["mae"]
                for k in ("h", "side")
            }
        tests = ["all", "nonpoor", *[k for k in scores if k.isdigit()]]
        comparison[name]["passes"] = all(
            comparison[name][s][k] <= 0 for k in ("side", "h") for s in tests
        ) and all(comparison[name]["all"][k] < 0 for k in ("side", "h"))
    print(
        {
            k: (round(v["h"]["mae"], 4), round(v["side"]["mae"], 2))
            for k, v in scores["all"]["scores"].items()
        }
    )
    print("Dominant candidates", [k for k, v in comparison.items() if v["passes"]])
    save(
        out / "powers.json",
        {
            "results": scores,
            "trials": data,
            "differences": comparison,
            "factors": factors,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
