"""Fixed comparisons across three previously studied summers."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

import collect_spawn
import numpy as np
import prepare_spawn as ps

from mt_data import HERE, SITES, YEARS, check, digest, prepare, read, save
from mt_predict import CANDIDATES, daily, measured, week

LEADS = np.arange(7, 15)
KEYS = ("week", "blend", "chosen")
TESTS = {
    "adult": (5, 68, "spring"),
    "rearing": (5, 64, "spring"),
    "holding": (5, 61, "all"),
    "gridley": (7, 64, "july"),
}
RIVERS = [np.arange(5), np.arange(5, 9)]


def avg(a, mask):
    return float(np.mean(a[mask])) if np.any(mask) else None


def rmse(e):
    return float(np.sqrt(np.mean(e * e))) if e.size else None


def rates(e):
    valid = np.isfinite(e)
    return {
        "n": valid.sum(),
        "rmse": rmse(e[valid]),
        "bias": avg(e, valid),
        "absolute": avg(abs(e), valid),
    }


def equal(e):
    values = [rmse(v[np.isfinite(v)]) for v in e.transpose(1, 0, 2)]
    finite = [v for v in values if v is not None]
    return rmse(np.array(finite))


def summary(e):
    return {
        "equal": equal(e),
        "point": rates(e),
        "day14": equal(e[:, :, -1:]),
        "spring": equal(e[:22]),
        "july": equal(e[22:]),
        "sites": {s: rates(e[:, i]) for i, s in enumerate(SITES)},
        "leads": {int(k): equal(e[:, :, i : i + 1]) for i, k in enumerate(LEADS)},
        "without": {s: equal(np.delete(e, i, axis=1)) for i, s in enumerate(SITES)},
    }


def mixed(t, p):
    return np.isfinite(t) & np.isfinite(np.stack(list(p.values()))).all(0)


def compare(t, p):
    ok = mixed(t, p)
    return {k: summary(np.where(ok, v - t, np.nan)) for k, v in p.items()}


def masks(y):
    x, z, h = prepare(y)
    p, d = daily(x, h)
    pred = {k: week(v) for k, v in p.items()}
    obs = measured(z)
    valid = mixed(obs, pred)
    target = x["time"][:, None] + 86400 * LEADS
    sites = {}
    partial = measured(z, "partial")
    clean = measured(z, "clean")
    civil = measured(prepare(y, "civil")[1])
    quality = {
        "complete": obs,
        "clean": clean,
        "partial": partial,
        "clock": civil,
        "warm": obs + 0.3,
        "cool": obs - 0.3,
    }
    hist = x["hourly"][:, :, -7:]
    for i, s in enumerate(SITES):
        a = valid[:, i]
        active = d["ready"][:, i]
        mean = week(z["hourly"][:, i].mean(-1))
        sites[s] = {
            "eligible_history": active.sum(),
            "future": np.isfinite(obs[:, i]).sum(),
            "paired": a.sum(),
            "dates": len(np.unique(target[a])),
            "day14": a[:, -1].sum(),
            "target_peak_above_mean": avg(obs[:, i] - mean, a),
            "per_test": {k: mixed(v, pred)[:, i].sum() for k, v in quality.items()},
            "all_last_slots": (active & np.isfinite(hist[:, i, :, -1]).all(-1)).sum(),
            **{k: avg(v[:, i], active) for k, v in d.items() if k != "ready"},
        }
    return (
        pred,
        obs,
        quality,
        {
            "sites": sites,
            "maximum": valid.size,
            "target": np.isfinite(obs).sum(),
            "n": valid.sum(),
            "dates": sum(v["dates"] for v in sites.values()),
            "day14": valid[:, :, -1].sum(),
        },
    )


def develop():
    check("pre")
    p, t, _, support = masks(2023)
    scores = compare(t, p)
    key = min(CANDIDATES, key=lambda k: scores[k]["equal"])
    doc = {
        "development": 2023,
        "choice": key,
        "candidates": CANDIDATES,
        "support": support,
        "scores": scores,
        "protocol": digest(HERE / "pre.json"),
    }
    if (HERE / "chosen.json").exists():
        import json

        assert json.loads(json.dumps(doc, default=lambda x: x.tolist())) == read(
            "chosen"
        )
    save("chosen", doc)
    print(key, {k: round(v["equal"], 4) for k, v in scores.items()})


def all_rows(y, key):
    p, t, u, s = masks(y)
    common = np.isfinite(np.stack(list(p.values()))).all(0)
    q = {k: np.where(common, p[k if k != "chosen" else key], np.nan) for k in KEYS}
    return p, t, u, s, q


def stress(y):
    # Reconstruct predictors for each issue with later observations erased.
    x, _, h = prepare(y)
    base, _ = daily(x, h)
    complete = 0
    with patch.object(collect_spawn, "CACHE", Path(os.environ["BIOCACHE"])):
        for i in range(39):
            test, _ = ps.sample(y, truncate=i + 1)
            cut = {k: v[: i + 1] for k, v in h.items()}
            trial, _ = daily(test, cut)
            for k, v in trial.items():
                np.testing.assert_array_equal(v[-1], base[k][i])
            complete += 1
        # A delayed final observation means the complete-week launch cannot be used.
        embargo, _ = ps.sample(y, "embargo")
        clean = daily(embargo, h)[1]["ready"]
        assert not clean.any()
        exact = daily(x, h)[1]["ready"]
        earlier = np.isfinite(embargo["hourly"][:, :, -1, -3:]).any(-1)
    return {
        "masked_issues": complete,
        "eligible": exact.sum(),
        "delayed_strict": clean.sum(),
        "earlier_reading": (exact & earlier).sum(),
    }


def tests(y):
    chosen = read("chosen")["choice"]
    p, t, u, s, q = all_rows(y, chosen)
    comparison = compare(t, p)
    summary = {
        k: {"equal": v["equal"], "day14": v["day14"]} for k, v in comparison.items()
    }
    save(
        f"forecast-{y}",
        {
            "year": y,
            "support": s,
            "scores": comparison,
            "chosen": chosen,
            "stress": stress(y),
        },
    )
    print(
        y, {k: (round(v["equal"], 4), round(v["day14"], 4)) for k, v in summary.items()}
    )
    return u, q


if __name__ == "__main__":
    if sys.argv[1:] == ["select"]:
        develop()
    elif sys.argv[1:] == ["compare"]:
        develop()
        for y in YEARS:
            tests(y)
    else:
        raise RuntimeError("select or compare")
