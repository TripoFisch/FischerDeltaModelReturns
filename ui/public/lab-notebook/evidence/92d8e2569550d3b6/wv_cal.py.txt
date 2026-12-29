"""Lock control responses before using the 2026 observations."""

import numpy as np
from scipy.stats import rankdata

from wv_common import HERE, check, digest, put, read

CLOCK = ("fixed", "civil")


def profiles():
    pixels = read("pixels")["spatial"]
    timing = read("timing")
    scenes = read("chosen")["chosen"]
    for clock in CLOCK:
        for area, m in next(iter(pixels.values()))["metrics"].items():
            for source in m:
                cases = []
                for item in scenes:
                    key = item["id"]
                    value = pixels[key]["metrics"][area][source]["normal"]
                    obs = timing[key][clock]
                    cases.append(
                        {
                            "id": key,
                            "group": item["group"],
                            "area": value,
                            "stage": obs["stage"],
                            "q": obs["total_3"],
                            "branch": obs["branch_3"],
                        }
                    )
                yield clock, area, source, cases


def fit(x, y, robust):
    if len(x) < 2 or not np.ptp(x):
        return None
    if robust:
        i, j = np.triu_indices(len(x), 1)
        diff = x[i] - x[j]
        valid = diff != 0.0
        slope = np.median((y[i] - y[j])[valid] / diff[valid])
        intercept = np.median(y - slope * x)
    else:
        u = x - np.mean(x)
        slope = (u @ (y - y.mean())) / (u @ u)
        intercept = y.mean() - slope * x.mean()
    return [slope, intercept]


def convert(model, x):
    return model[0] * x + model[1]


def estimate(cases):
    controls = [
        r
        for r in cases
        if r["group"] == "calibration"
        and r["area"] is not None
        and r["stage"] is not None
    ]
    x = np.array([r["area"] for r in controls])
    y = np.array([r["stage"] for r in controls])
    n = len(x)
    out = {"n": n}
    if n < 5 or not np.ptp(x) or not np.ptp(y):
        return out
    ranked = np.corrcoef(rankdata(x), rankdata(y))[0, 1]
    out.update(
        {
            "x": [x.min(), x.max()],
            "y": [y.min(), y.max()],
            "stage_range": np.ptp(y),
            "rank": ranked,
            "support": bool(np.ptp(y) >= 0.5 and ranked >= 0.7),
        }
    )
    for key, robust in (("least", False), ("median", True)):
        pair = fit(x, y, robust)
        exclude = []
        residual = []
        for j in range(n):
            model = fit(np.delete(x, j), np.delete(y, j), robust)
            if model is not None:
                exclude.append(model)
                residual.append(convert(model, x[j]) - y[j])
        if len(exclude) < n or pair is None:
            out["support"] = False
            continue
        out[key] = {
            "model": pair,
            "omissions": exclude,
            "loo_rmse": np.sqrt(np.mean(np.array(residual) ** 2)),
            "loo_mae": np.mean(np.abs(residual)),
            "loo_max": np.max(np.abs(residual)),
        }
        if pair[0] <= 0:
            out["support"] = False
    return out


def validation():
    check()
    responses = {}
    for clock, area, source, cases in profiles():
        key = clock + "_" + area + "_" + source
        responses[key] = estimate(cases)
    names = (
        "wv_obs.py",
        "wv_cal.py",
        "wv_eval.py",
        "pixels.json",
        "timing.json",
        "chosen.json",
        "pre.json",
        "corridor.json",
        "rules.md",
    )
    put(
        "calibration",
        {"files": {n: digest(HERE / n) for n in names}, "responses": responses},
    )


if __name__ == "__main__":
    validation()
