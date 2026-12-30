"""Sensitivity only. Preserve all archived level and discharge clocks."""
import json
from pathlib import Path
import sys

import numpy as np
from components import OMEGA
from run import observations
from shear import advance, coefficients
from shear_score import X, SITES, get, masks

DAYS = "08-19 09-03 09-18 10-03 10-18 11-02 11-19".split()


def errors(y, estimate, stage=False):
    paired = np.isfinite(y)
    if not paired.any():
        return [0, 0.]
    diff = estimate[paired] - y[paired]
    if stage:
        diff -= diff.mean()
    return [len(diff), float(diff @ diff)]


def audit(d):
    net, q, k = get(d)
    _, _, excess, weight = coefficients(net)
    t = net["clock"]
    data, _ = observations(X, d, t)
    passage = masks(d, t)["rising"]
    times = np.arange(len(t))
    stage = data["TRN", 1]
    support = np.flatnonzero(np.isfinite(stage[4:-4]) & np.isfinite(stage[:-8]) & np.isfinite(stage[8:])) + 4
    angle = times[support] * OMEGA * 900
    cols = np.column_stack([np.cos(angle), np.sin(angle)])
    coef = np.linalg.lstsq(cols, stage[support] - stage[support].mean(), rcond=None)[0]
    cm = 0.01 * (cols @ (coef / np.linalg.norm(coef)))
    parts = {}
    for name, w in (("identity", 0 * weight), ("memory", weight), ("inertia", np.ones_like(weight))):
        change, _ = advance(net, q, k, excess, w)
        local = net["TRNz"][support] + change[support, list(SITES).index("TRN"), 1]
        clocks = {str(j): errors(stage[support + j], local, True) for j in (-4, 0, 4)}
        clocks["higher"] = errors(stage[support] + cm, local, True)
        clocks["lower"] = errors(stage[support] - cm, local, True)
        bands, dead = {}, {}
        for j, s in enumerate(SITES):
            for dim, (suffix, quantity) in enumerate((("q", 20), ("z", 1))):
                y = data[s, quantity]
                estimate = net[s + suffix] + change[:, j, dim]
                bands[s + suffix] = [errors(y[ix], estimate[ix], bool(dim))
                                     for ix in [slice(None), slice(0, 672), slice(672, None)]]
                if s == "TRN" and not dim:
                    for threshold in (0, 5, 10):
                        keep = passage & (abs(estimate) > threshold) & (abs(y) > threshold)
                        dead[str(threshold)] = [int(keep.sum()), int((estimate[keep] * y[keep] < 0).sum())]
        parts[name] = dict(clocks=clocks, bands=bands, dead=dead)
    return parts


def pooled(rows):
    a = np.array(list(rows))
    n = int(a[:, 0].sum())
    return dict(n=n, rmse=float(np.sqrt(a[:, 1].sum() / n)) if n else None)


def grade(data):
    results = {}
    for mode in data[DAYS[0]]:
        result = results[mode] = dict(sites={})
        result["clocks"] = {j: pooled(data[d][mode]["clocks"][j] for d in DAYS)
                            for j in ("-4", "0", "4", "higher", "lower")}
        result["clocks"]["rating"] = pooled(data[d][mode]["clocks"]["-4" if d < "11-01" else "0"] for d in DAYS)
        result["clocks"]["november"] = pooled(data[d][mode]["clocks"]["0"] for d in DAYS[-2:])
        result["october_rise"] = data["10-18"][mode]["dead"]
        for s in data[DAYS[0]][mode]["bands"]:
            days = [data[d][mode]["bands"][s] for d in DAYS]
            ref = [data[d]["identity"]["bands"][s] for d in DAYS]
            wins = sum(a[0][1] < b[0][1] for a, b in zip(days, ref))
            assert all(a[0][0] == b[0][0] for a, b in zip(days, ref))
            result["sites"][s] = dict(full=pooled(a[0] for a in days),
                                       week1=pooled(a[1] for a in days),
                                       week2=pooled(a[2] for a in days),
                                       wins=wins,
                                       omit={d: pooled(row[0] for name, row in zip(DAYS, days) if name != d) for d in DAYS})
    return results


if __name__ == "__main__":
    out = Path(sys.argv[1])
    days = {d: audit(d) for d in DAYS}
    score = grade(days)
    for key, item in score.items():
        print(key, {s: round(m["rmse"], 6) for s, m in item["clocks"].items()}, item["october_rise"])
        print([(s, m["wins"]) for s, m in item["sites"].items() if m["full"]["n"]])
    for name, obj in (("days", days), ("summary", score)):
        (out / (name + ".json")).write_text(json.dumps(obj, indent=1, allow_nan=False) + "\n")
