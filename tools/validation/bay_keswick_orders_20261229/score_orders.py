"""Two-phase frozen choices, common-support scorekeeping and negative controls."""

import sys

import numpy as np

from forecast_orders import (
    AHEAD,
    FAMILY,
    balance,
    combined,
    day_fields,
    distribution,
    families,
    hold,
    mapping,
    supplied,
)
from issued_orders import GROUP, OPEN
from measure_orders import GAGES, extract
from orders_source import read, save
from state_orders import metrics

CASES = ("main", "lag", "embargo", "plus", "minus")
TARGET = ("verify_plus", "verify_minus")
CANDIDATES = {
    "budget": FAMILY,
    "anticipation": AHEAD,
    "risk": ("risk_mean", "risk_median", "risk_upper", "risk_blend"),
    "mapping": ("map_direct", "map_offset", "map_fit"),
    "balance": ("balance_residual", "balance_anchored", "balance_advance"),
}


def choose(groups, fit):
    rows = {}
    for k in groups:
        for d in GROUP[k]:
            x, y, _ = extract(k, d)
            q = families(x, day_fields(k, d), fit)
            rows[k, d] = {**q["budget"], **q["anticipation"], "actual": y["KWK20"]}
    return rank(rows, ("budget", "anticipation"))


def rank(rows, names):
    y = np.stack([v["actual"] for v in rows.values()])
    out = {}
    for family in names:
        preds = {k: np.stack([v[k] for v in rows.values()]) for k in CANDIDATES[family]}
        support = np.logical_and.reduce(
            [np.isfinite(y), *(np.isfinite(a) for a in preds.values())]
        )
        score = {k: metrics((a - y)[support]) for k, a in preds.items()}
        assert support.any() and len(rows) == 22
        out[family] = {
            "method": min(score, key=lambda k: score[k]["rmse"]),
            "scores": score,
        }
    return out


def run(x, f, fit, method):
    ans = families(x, f, fit)
    a = {**ans["budget"], **ans["anticipation"]}
    add, members = distribution(x, f, fit, method)
    for prefix, v in (
        ("risk", add),
        ("map", mapping(x, f, fit, method)),
        ("balance", balance(x, f)),
    ):
        a.update({prefix + "_" + k: v1 for k, v1 in v.items()})
    low, high = np.quantile(members, (0.1, 0.9), axis=1)
    out = {
        "KWK20": a,
        "SHA76": ans["inflow"],
        "SHA94": ans["wetness"],
        "KES23": {**hold(x, "KES23"), "direct": a["map_direct"], "river": a[method]},
    }
    for j, key in enumerate(GAGES[1:]):
        out[key] = supplied(x, f, key, 7 + j)
    # The storage choice is frozen before shared local-source routing tests.
    for name in (method, "risk_mean", "map_direct", "hold"):
        for z, v in combined(x, f, a[name]).items():
            out["BND20"][name + "_" + z] = v
    return out, low, high


def collect(groups, fit, method, case="main"):
    arr = {}
    for k in groups:
        for d in GROUP[k]:
            x, y, cnt = extract(k, d, case)
            fields = day_fields(k, d)
            q, a, b = run(x, fields, fit, method)
            # A second independent assembly of the predictors from truncated
            # observations must give exactly the same predictions and bounds.
            clipped, v, _ = extract(k, d, case, cut=True)
            assert all(np.isnan(vals).all() for vals in v.values())
            r, m, n = run(clipped, fields, fit, method)
            assert set(q) == set(r)
            for key, p in q.items():
                assert set(p) == set(r[key])
                for name, val in p.items():
                    assert val.shape == (14,)
                    assert np.array_equal(val, r[key][name], equal_nan=True)
            assert np.array_equal(a, m, equal_nan=True) and np.array_equal(
                b, n, equal_nan=True
            )
            arr[k, d] = {"x": x, "y": y, "count": cnt, "q": q, "low": a, "high": b}
    return arr


def fields(arr, key, factor=1):
    y = np.stack([v["y"][key] for v in arr.values()])
    if key != "SHA94":
        y *= factor
    choices = next(iter(arr.values()))["q"][key]
    forecasts = {k: np.stack([v["q"][key][k] for v in arr.values()]) for k in choices}
    return y, forecasts


def point(y, q, high=None):
    ok = np.isfinite(y) & np.isfinite(q)
    z = np.where(ok, q - y, np.nan)
    rec = {"all": metrics(z), "week2": metrics(z[:, 7:]), "day14": metrics(z[:, 13:])}
    if high is not None:
        actual = y >= high
        signal = q >= high
        rec["high"] = {
            "limit": high,
            "hit": int((ok & actual & signal).sum()),
            "miss": int((ok & actual & ~signal).sum()),
            "false": int((ok & ~actual & signal).sum()),
            "none": int((ok & ~actual & ~signal).sum()),
        }
    return rec


def interval(y, a, b):
    out = {}
    for name, j in (("all", 0), ("week2", 7), ("day14", 13)):
        target = y[:, j:]
        l, h = a[:, j:], b[:, j:]
        ok = np.isfinite(target) & np.isfinite(l) & np.isfinite(h)
        if not ok.any():
            out[name] = None
            continue
        t, u, v = target[ok], l[ok], h[ok]
        assert np.all(u <= v)
        out[name] = {
            "n": int(ok.sum()),
            "coverage": np.mean((t >= u) & (t <= v)),
            "below": int((t < u).sum()),
            "above": int((t > v).sum()),
            "width": (v - u).mean(),
            "score": (
                v - u + 10 * np.maximum(0, u - t) + 10 * np.maximum(0, t - v)
            ).mean(),
        }
    return out


def score(data, threshold, full=False, factor=1.0):
    out = {}
    for key, hi in threshold.items():
        y, p = fields(data, key, factor)
        results = {}
        for name, q in p.items():
            entry = point(y, q, hi)
            if full:
                entry["leads"] = [metrics(q[:, i] - y[:, i]) for i in range(14)]
            results[name] = entry
        # Provider lead may be shorter. Never compare a full-horizon score
        # against a shorter forecast, even where a day's persistence is easy.
        for peer in ("det", "mean"):
            if peer not in p:
                continue
            if key == "KWK20" or key == "SHA94":
                continue
            take = np.isfinite(p[peer]) & np.isfinite(y)
            for name, q in p.items():
                pair = take & np.isfinite(q)
                common = np.where(pair, y, np.nan)
                results[name][peer + "_pair"] = {
                    "candidate": metrics(q - common),
                    "reference": metrics(p[peer] - common),
                }
        if key == "KWK20":
            out["interval"] = interval(
                y,
                np.stack([v["low"] for v in data.values()]),
                np.stack([v["high"] for v in data.values()]),
            )
        out[key] = results
    return out


def thresholds(fit):
    return {
        "KWK20": fit["river_threshold"],
        "KES23": fit["outlet_threshold"],
        "SHA76": fit["inflow_threshold"],
        "SHA94": None,
        **dict(zip(GAGES[1:], fit["downstream"], strict=True)),
    }


def screens(phase):
    fit = read("fit")
    high = thresholds(fit)
    if phase == "development":
        groups = OPEN
        choices = choose(groups, fit)
    elif phase == "challenge":
        from seal_orders import check

        check()
        groups = ("new",)
        choices = read("choices")
    else:
        raise ValueError("Specify development or challenge")
    method = choices["anticipation"]["method"]
    base = collect(groups, fit, method)
    if phase == "development":
        picks = rank(
            {
                kd: {"actual": v["y"]["KWK20"], **v["q"]["KWK20"]}
                for kd, v in base.items()
            },
            ("risk", "mapping", "balance"),
        )
        choices.update(picks)
        save("choices", choices)
    q = score(base, high, full=True)
    print(phase, len(base), {k: v["method"] for k, v in choices.items()})
    for key in ("KWK20", "SHA76", "SHA94", "KES23", "BND20"):
        print(
            key,
            {
                k: round(v["all"]["rmse"], 2)
                for k, v in q[key].items()
                if v["all"] is not None
            },
        )
    print("bounds", q["interval"])
    save("overall-" + phase, q)
    for k in groups:
        group = {j: w for j, w in base.items() if j[0] == k}
        save("scores-" + k, score(group, high))
    stress = {}
    for case in CASES[1:]:
        ass = collect(groups, fit, method, case)
        stress[case] = score(ass, high)
    for case, factor in zip(TARGET, [1.05, 0.95], strict=True):
        stress[case] = score(base, high, factor=factor)
    save("sensitivity-" + phase, stress)


if __name__ == "__main__":
    screens(sys.argv[1])
