"""Preselect the historical analogue and the new daily phase on 2023 alone."""

import sys

import numpy as np

from analogue_feather import ANALOGUE, BRANCH, alternatives
from assess_feather import SPLIT, apply, broad, focus, tests, years
from extrema_feather import TIMES, fit, predict_extremes
from feather_data import launch
from feather_inputs import read, save
from flow_feather import predict
from skill_feather import errors, grouped, point


def combined(methods, picks):
    p = methods[picks["branch"]].copy()
    p[:, :, 3] = methods[picks["riffle"]][:, :, 3]
    return p


def extremes(q, y):
    # Preserve full 24-hour support separately from any available hours.
    return {
        "minimum": point(q.min(-1), y.min(-1)),
        "maximum": point(q.max(-1), y.max(-1)),
        "combined": errors(np.stack([q.min(-1) - y.min(-1), q.max(-1) - y.max(-1)])),
    }


def choose(x, z, paths, baseline):
    methods, _ = alternatives(x, "main", paths[baseline["daily"]])
    scores = {
        "riffle": {
            k: errors(methods[k][:, :, 3] - z["daily"][:, :, 3]) for k in ANALOGUE
        },
        "branch": {
            k: errors(methods[k][:, :, :3] - z["daily"][:, :, :3]) for k in BRANCH
        },
    }
    picks = {k: min(v, key=lambda name: v[name]["rmse"]) for k, v in scores.items()}
    q = combined(methods, picks)
    modes = predict_extremes(x, "main", q)
    scores["shape"] = {k: extremes(modes[k], z["observed"])["combined"] for k in TIMES}
    picks["shape"] = min(TIMES, key=lambda k: scores["shape"][k]["rmse"])
    return {"selections": picks, "all_scores": scores}


def paths(x, case, base, choice):
    result, notes = alternatives(x, case, base)
    result["joined"] = combined(result, choice)
    prof = predict_extremes(x, case, result["joined"])
    return result, prof, notes


def check_rows(x, z, base, choice, p, h, case):
    # Verify the forecast is invariant to which other starts are present.
    take = np.arange(len(x["start"]))[::-1]
    u = {k: v[take] for k, v in x.items()}
    other, w, _ = paths(u, case, base[take], choice)
    for k, v in other.items():
        np.testing.assert_allclose(v, p[k][take], atol=1e-10, rtol=0, equal_nan=True)
    for k, v in w.items():
        np.testing.assert_allclose(v, h[k][take], atol=1e-10, rtol=0, equal_nan=True)


def run(y, baseline, choice):
    x, z, t, _s, prior = apply(y, "main", baseline)
    base = t[baseline["daily"]]
    result, prof, notes = paths(x, "main", base, choice)
    check_rows(x, z, base, choice, result, prof, "main")
    controls = {k: t[k] for k in ("hold", "mean", baseline["daily"])}
    all_scores = {
        "daily": {k: grouped(v, z["daily"]) for k, v in {**controls, **result}.items()},
        "extrema": {k: extremes(v, z["observed"]) for k, v in prof.items()},
        "profile": {k: grouped(v, z["observed"]) for k, v in prof.items()},
    }
    save(f"pair-errors-{y}", all_scores)
    save(f"neighbors-{y}", notes)
    names = {"daily": "joined", "timing": choice["shape"]}
    result.update(controls)
    events = {k: focus(x, z, result, prof, prior, names, ix) for k, ix in SPLIT.items()}
    events["all_rivers"] = broad(z, result, prof, prior, names)
    save(f"pair-events-{y}", events)
    variants = {
        "main": tests(result, prof, z, prior, names, 0.0),
        "verify_warm": tests(result, prof, z, prior, names, 0.3),
        "verify_cold": tests(result, prof, z, prior, names, -0.3),
    }
    for k in ("warm", "cold", "civil", "embargo"):
        x1, y1, t1, _, old = apply(y, k, baseline)
        p, c, _ = paths(x1, k, t1[baseline["daily"]], choice)
        p["mean"] = t1["mean"]
        variants[k] = tests(p, c, y1, old, names, 0.0)
    save("pair-stress-" + str(y), variants)
    print(y, "combined", choice)
    for split in ("original", "extension"):
        v = events[split]["chosen"]
        print(
            split,
            "rmse",
            [
                (
                    k,
                    round(v["daily_error"][k]["all"]["rmse"], 3)
                    if v["daily_error"][k]["all"]
                    else None,
                )
                for k in ("all", "FRA")
            ],
            "warm",
            v["17.5"]["FRA"]["daily"],
            "high",
            v["20.5"]["all"]["daily"],
        )
    print(
        "extremes",
        {k: round(v["combined"]["rmse"], 4) for k, v in all_scores["extrema"].items()},
    )


def merged(x, case):
    control = read("selection")["picked"]
    choice = read("pair-choice")["selections"]
    base = predict(x, case, control)[0][control["daily"]]
    p, h, _ = paths(x, case, base, choice)
    return p["joined"], h[choice["shape"]]


if __name__ == "__main__":
    baseline = read("selection")["picked"]
    if sys.argv[1] == "development":
        save("extreme-fit", {mode: fit(mode) for mode in ("main", "civil")})
        x, z = launch(2023)
        save("pair-choice", choose(x, z, predict(x, "main", baseline)[0], baseline))
    for y in years(sys.argv[1]):
        run(y, baseline, read("pair-choice")["selections"])
