"""Keep every local conductance value out of the regional pressure arm."""

import json
from contextlib import chdir
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import PREV, compare, save


def run(k, info):
    from profile import weights

    from supply import stack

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
    data["remote_local"] = data["regional"]
    for tag, (x, mid) in data.items():
        L = 30000.0 if tag == "regional" else float(w["length"])
        v, s, diag = stack(u, x, mid, H, 12, 60, 1, L, abs(x) * L)
        diff = s[:, :6].mean(1) - s[:, 6:].mean(1)
        if k.endswith("CM24"):
            j = s @ (weights(4 * 0.3048, H, 12) - weights(30 * 0.3048, H, 12))
        else:
            j = diff
        n = round(h[0] / 0.3)
        z = info["first_m"] + 0.3 * np.arange(n)
        f = np.clip(n / 2.0 - np.arange(n), 0.0, 1.0) * 2.0 / n
        d = (v @ weights(z, H, 12).T) @ ((f - f[::-1]) * 0.5)
        results[tag] = (d, j, diag)
    results["neutral"] = local(u, g, h, c, "neutral")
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
            for tag in ("local", "lag", "slow", "regional", "split", "remote_local"):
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
        "test",
        {"cases": {k: run(k, r) for k, r in data.items() if not r.get("missing")}},
    )
