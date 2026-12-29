"""Score interventions against both raw solar and the guard, preserving every mask."""

import copy
import json
import os
import sys
from pathlib import Path

import numpy as np

from heat_waves import ARMS, offsets
from thermal_memory import HERE, H, inputs, put, sun
from thermal_scores import collect, evaluate
from thermal_years import set_year


def report(name, year, names, groups, y, x, trials):
    methods = (*sun.METHODS, "guard", *trials)
    scores, flags = collect(names, groups, y, x, methods, None)
    fixed = json.loads((HERE / f"transfer-{year}-scores.json").read_text())
    for group in groups:
        for a in ["solar", "guard"]:
            for k, z in scores[group]["all"].items():
                if z:
                    for m in ("daily", "hourly"):
                        assert z[m][a] == fixed[group]["all"][k][m][a]
    put(f"{name}-{year}-scores.json", scores)
    put(f"{name}-{year}-flags.json", flags)
    details = {"raw": evaluate(scores, flags, trials)}
    guarded = copy.deepcopy(scores)
    ranges = copy.deepcopy(flags)

    def replace(d):
        if isinstance(d, dict):
            if "solar" in d:
                d["solar"] = d["guard"]
            for v in d.values():
                replace(v)

    replace(guarded)
    replace(ranges)
    details["guard"] = quality = evaluate(guarded, ranges, trials)
    for group, sites in groups.items():
        for method in trials:
            gain = {}
            for site in sites:
                d = scores[group]["sites"][site].get("all")
                if d:
                    gain[site] = d["days"] * (
                        d["daily"]["guard"]["rms"] ** 2 - d["daily"][method]["rms"] ** 2
                    )
            largest = max(gain, key=lambda k: abs(gain[k]))
            rem = sum(gain.values()) - gain[largest]
            test = quality[method][group]
            test.update(largest=largest, sse_without=rem, sse_gain=gain)
            test["passes"] = bool(
                test["qualified"]
                and rem > 0
                and details["raw"][method][group]["qualified"]
            )
    put(f"{name}-{year}-summary.json", details)
    return quality


def run(year, label="waves", apply=offsets, methods=ARMS):
    assert year in (2024, 2026)
    set_year(year)
    groups, raw = inputs()
    if year == 2024:
        with np.load(HERE / "weather-2024.npz") as f:
            raw = {s: f[s] for s in raw}
    with np.load(Path(os.environ["RESEARCH"]) / f"build/transfer-{year}.npz") as z:
        names, base, truth = z["names"].tolist(), z["forecast"][..., :6], z["obs"]
    assert list(raw) == names
    pred = np.repeat(base[..., -1:], len(methods), axis=-1)
    for i, t in enumerate(sun.ISSUES):
        for j, s in enumerate(names):
            if not np.isfinite(base[i, j, 0, 0, -1]):
                continue
            if not np.array_equal(base[i, j, ..., -1], base[i, j, ..., -2]):
                continue
            a = raw[s]
            p = a[(a[:, 0] <= t) & (a[:, 0] > t - 90 * 24 * H)]
            assert -2 <= (p[-1, 0] - t) / H <= 0 and np.isfinite(p[:, 1]).all()
            values = apply((p[:, 0] - t) / H, p[:, 1])
            assert np.isfinite(values).all()
            pred[i, j] += values.reshape(14, 24, -1)
    qual = report(
        label,
        year,
        names,
        groups,
        truth,
        np.concatenate((base, pred), axis=-1),
        methods,
    )
    print(year, [a for a, k in qual.items() if all(v["passes"] for v in k.values())])


if __name__ == "__main__":
    run(int(sys.argv[1]))
