"""Calibration support diagnostics. Challenge outcomes stay fixed throughout."""

from collections import defaultdict
from dataclasses import asdict, replace
from functools import lru_cache

import numpy as np

from flume_geometry import shape
from flume_measurements import CHALLENGE, TRAIN, measures
from flume_sources import save
from flume_surface import assess, solve

N = 256
SEED = 20261229
RULES = {
    "divided": ("manning", "divided"),
    "shared": ("manning", "shared"),
    "area": ("pressure", "area"),
}
COLS = ("level_mm", "mean_speed_pct", "width_pct", "flow_pct")


@lru_cache
def table(site):
    return measures(site)


def draw(site, rng):
    z = table(site)
    qs, pos = np.unique(z[:, 1], return_inverse=True)
    choices = []
    for part in np.array_split(np.arange(len(qs)), 3):
        for i in rng.choice(part, size=len(part), replace=True):
            choices.extend(np.where(pos == i)[0])
    return z[np.array(choices)]


def held(p):
    pieces = []
    out = {}
    for site in CHALLENGE:
        v = assess(shape(site), table(site), p)
        assert float(np.max(abs(v["inversion_m3_s"]))) < 1.0e-9
        arr = np.stack([v[k] for k in COLS]).T
        pieces.append(arr)
        out[site] = np.sqrt(np.mean(arr**2, axis=0))
    out["all"] = np.sqrt(np.mean(np.concatenate(pieces) ** 2, axis=0))
    return out


def fixed():
    cal = [(shape(s), table(s)) for s in TRAIN]
    base = solve(cal, "pressure", "area")
    out = {}
    for val in (0.003, 0.03, 0.1, 0.25):
        p = solve(
            cal, "pressure", "area", replace(base, drag_smooth=val, drag_rough=val)
        )
        out[str(val)] = {
            "fit": asdict(p),
            "scores": {
                s: dict(zip(COLS, arr, strict=True)) for s, arr in held(p).items()
            },
        }
    return out


def compact(x):
    vals = np.asarray(x)
    return {
        "q05": np.quantile(vals, 0.05),
        "median": np.quantile(vals, 0.5),
        "q95": np.quantile(vals, 0.95),
        "max": np.max(vals),
        "min": np.min(vals),
    }


def main():
    rng = np.random.default_rng(SEED)
    param = defaultdict(lambda: defaultdict(list))
    errors = defaultdict(lambda: defaultdict(list))
    for i in range(N):
        cal = [(shape(s), draw(s, rng)) for s in TRAIN]
        for method, rule in RULES.items():
            p = solve(cal, *rule)
            for key, item in asdict(p).items():
                if isinstance(item, str):
                    continue
                param[method][key].append(item)
            for site, v in held(p).items():
                errors[method][site].append(v)
        if (i + 1) % 32 == 0:
            print(i + 1, flush=True)
    out = {"repeats": N, "seed": SEED, "fixed": fixed(), "parameters": {}, "scores": {}}
    for method, params in param.items():
        out["parameters"][method] = {key: compact(x) for key, x in params.items()}
        out["parameters"][method]["upper_drag_fraction"] = np.mean(
            np.array(params["drag_smooth"]) >= 0.25 - 1.0e-7
        )
        result = {}
        for site, v in errors[method].items():
            base = np.array(errors["divided"][site])
            assert np.min(base) >= 0
            ratio = np.divide(
                np.array(v), base, out=np.zeros_like(base), where=base > 0
            )
            result[site] = {
                name: {
                    "rmse": compact(np.array(v)[:, i]),
                    "ratio_to_divided": compact(ratio[:, i])
                    if np.min(base[:, i]) > 0
                    else None,
                    "fraction_lower": np.mean(np.array(v)[:, i] < base[:, i]),
                    "exact_zero_denominators": int((base[:, i] == 0).sum()),
                }
                for i, name in enumerate(COLS)
            }
        out["scores"][method] = result
        print(
            method,
            result["all"]["level_mm"],
            out["parameters"][method]["upper_drag_fraction"],
        )
    save("stability", out)


if __name__ == "__main__":
    main()
