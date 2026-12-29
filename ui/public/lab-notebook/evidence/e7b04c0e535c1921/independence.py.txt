"""Keep every local conductance value out of the regional pressure arm."""

import json
from contextlib import chdir
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import PREV, compare, save


def run(k, info):
    from profile import stack, weights

    from overturn import limited

    w = load(k)
    m = k[:7]
    with chdir(PREV):
        a, _ = compare.prior("MRZ", m, w["clock"])
        b, _ = compare.prior("MAL", m, w["clock"])
    imposed = w["inst"]
    lag = np.r_[np.nan, imposed[:-1]]
    w["keep"] = w["keep"] & np.isfinite(lag + a + b)
    u, g, h, c = conditions(w)
    results = {"split": local(u, g, h, c, "coupled")}
    H = info["pressure_m"][2]
    data = {
        "local": (g, c),
        "lag": (lag, np.r_[np.nan, c[:-1]]),
        "slow": (w["slow"], c),
        "regional": ((a - b) / 30000, 0.5 * (a + b)),
    }
    for tag, (x, mid) in data.items():
        _v, s, info = stack(u, x, mid, H, 12, 60, 1, 1)
        diff = s[:, :6].mean(1) - s[:, 6:].mean(1)
        if k.endswith("CM24"):
            j = s @ (weights(4 * 0.3048, H, 12) - weights(30 * 0.3048, H, 12))
        else:
            j = diff
        previous = np.r_[0.0, np.nan_to_num(diff[:-1])]
        d = limited(w["clock"], u, x, H, previous, 1)
        neutral = limited(w["clock"], u, x, H, previous * 0, 1)
        results[tag] = (d, j, info)
        results[tag + "_zero"] = (neutral, j * 0, info)
    report = score(w, results)
    y = w["jump"]
    if np.isfinite(y).any():
        mean = y[w["keep"] & (np.arange(len(u)) < 1344)].mean()
        report["prior_mean"] = mean
        for i, r in enumerate(report["halves"]):
            ok = w["keep"] & (np.arange(len(u)) // 1344 == i)
            obs = y[ok]
            r["prior_error"] = np.sqrt(np.mean((mean - obs) ** 2))
            r["centered"] = {}
            for tag in ("local", "lag", "slow", "regional", "split"):
                x = results[tag][1][ok]
                err = x - obs
                r["centered"][tag] = {
                    "correlation": np.corrcoef(x, obs)[0, 1]
                    if x.std() > 0 and obs.std() > 0
                    else None,
                    "rms": err.std(),
                    "unexplained": obs.std(),
                }
    return report


if __name__ == "__main__":
    data = json.loads(Path("section.json").read_text())["profiles"]
    save(
        "independence",
        {"cases": {k: run(k, r) for k, r in data.items() if not r.get("missing")}},
    )
