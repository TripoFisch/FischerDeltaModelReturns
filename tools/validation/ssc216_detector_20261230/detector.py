"""Station response to historical direct concentrations. No reverse fitting on test sites."""

import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import bottle_bands as old
import field
import numpy as np
from grain_audit import samples
from score import fixed_rules

METHODS = ("ratio", "slope", "isotonic")


def inverse(rule, value):
    a, b = rule
    data = np.asarray(value, float)
    if not (a > 0 and np.isfinite(data).all() and np.min(data) >= 0):
        raise ValueError("Bad optical inversion")
    return np.power(data / 10**b, 1.0 / a)


def originals():
    y = {}
    for sample in samples():
        if sample["cdec"]:
            d = (datetime.fromisoformat(sample["time"]) - 8 * field.HOUR).date()
            k = field.SITES[sample["site"]], d
            if k in y:
                raise ValueError("Duplicate agency reading")
            y[k] = float(sample["cdec"])
    return y


def monotone(x, y):
    """Weighted pooling of adjacent violations after tied concentrations are merged."""
    keys, ix, weight = np.unique(x, return_inverse=True, return_counts=True)
    total = np.bincount(ix, weights=y)
    stack = []
    for j, w in enumerate(weight):
        stack.append((j, j + 1, w, total[j]))
        while (
            len(stack) >= 2
            and stack[-2][3] * stack[-1][2] > stack[-1][3] * stack[-2][2]
        ):
            _, b, n, r = stack.pop()
            a, _, k, s = stack.pop()
            stack.append((a, b, n + k, s + r))
    fitted = np.empty(len(keys))
    for a, b, n, s in stack:
        fitted[a:b] = s / n
    if (np.diff(fitted) < -1.0e-12).any():
        raise ValueError("Monotonicity")
    return keys, fitted


def curve(name, x, y, t, rule):
    baseline = inverse(rule, t)
    if len(x) < 10:
        return baseline, "short"
    if name == "ratio":
        return baseline * np.median(y / inverse(rule, x)), "used"
    if t < x.min() or t > x.max():
        return baseline, "outside"
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return baseline, "flat"
    if name == "slope":
        i, j = np.triu_indices(len(x), 1)
        usable = x[i] != x[j]
        a, b = i[usable], j[usable]
        p = np.median(np.log(y[a] / y[b]) / np.log(x[a] / x[b]))
        if not np.isfinite(p) or p <= 0:
            return baseline, "nonpositive_slope"
        intercept = np.median(np.log(y) - p * np.log(x))
        prediction = np.exp(p * np.log(t) + intercept)
        if not np.isfinite(prediction):
            raise ValueError("Nonfinite fit")
        return prediction, "used"
    if name != "isotonic":
        raise ValueError("Unknown curve")
    knots, fitted = monotone(x, y)
    if np.ptp(fitted) < 1.0e-12:
        return baseline, "flat"
    return np.interp(t, knots, fitted), "used"


def losses(a):
    return {"bias": np.mean(a), "mae": np.mean(abs(a)), "rmse": np.sqrt(np.mean(a * a))}


def compare(base, errors):
    if not len(base):
        return {"n": 0, "better": False, "stable": False}
    out = {
        "n": len(base),
        "fixed": losses(base),
        "case": losses(errors),
        "wins": int((abs(errors) < abs(base)).sum()),
    }
    out["better"] = all(out["case"][k] < out["fixed"][k] for k in ("mae", "rmse"))
    out["stable"] = False
    if len(base) >= 2:
        delta = np.array([abs(errors) - abs(base), errors**2 - base**2])
        worst = (delta.sum(axis=1) - delta.min(axis=1)) / (len(base) - 1)
        out["worst_mae_mse_change_omit_one"] = worst.tolist()
        out["stable"] = bool(np.all(worst < 0))
    return out


def report(train, test, source, policy, rules):
    site = test[0].site
    rule = rules[site]
    archive = [old.prior(train, t, "home", policy)[0] for t in test]
    observed = np.array([source[t.site, t.day] for t in test])
    np.testing.assert_allclose(
        observed, inverse(rule, [t.pred for t in test]), rtol=1e-11, atol=0.0
    )
    base = inverse(rule, [t.y for t in test]) - observed
    warm = np.array([5 <= row.day.month <= 10 for row in test])
    out = {"unit": test[0].unit, "count": len(test), "candidate": {}}
    x = [np.array([t.y for t in history]) for history in archive]
    y = [np.array([source[t.site, t.day] for t in history]) for history in archive]
    out["training_counts"] = [len(v) for v in x]
    out["outside"] = sum(
        1
        for values, row in zip(x, test, strict=True)
        if len(values) >= 10 and (row.y < values.min() or row.y > values.max())
    )
    for name in METHODS:
        predictions = [
            curve(name, c, o, v.y, rule) for c, o, v in zip(x, y, test, strict=True)
        ]
        used = np.array([how == "used" for _, how in predictions])
        errors = np.array([y for y, _ in predictions]) - observed
        board = {"status": Counter(how for _, how in predictions)}
        for label, mask in (
            ("all", np.ones(len(test), bool)),
            ("active", used),
            ("warm", used & warm),
            ("cool", used & ~warm),
        ):
            board[label] = compare(base[mask], errors[mask])
        board["meets"] = bool(
            used.sum() >= 10
            and all(
                board[key]["better"] and board[key]["stable"]
                for key in ("all", "active")
            )
            and all(board[k]["better"] for k in ("warm", "cool") if board[k]["n"] >= 5)
        )
        out["candidate"][name] = board
    return out


def run():
    train, test = old.panel()
    source = originals()
    rules = fixed_rules()
    rows = {
        p: {
            s: report(train, [v for v in test if v.site == s], source, p, rules)
            for s in sorted({v.site for v in test})
        }
        for p in ("analysis90", "analysis180")
    }
    return {
        "scores": rows,
        "qualified": [
            name
            for name in METHODS
            if all(
                z["candidate"][name]["meets"] for r in rows.values() for z in r.values()
            )
        ],
    }


if __name__ == "__main__":
    result = run()
    payload = (
        json.dumps(result, allow_nan=False, indent=2, default=lambda x: x.item()) + "\n"
    )
    with Path(sys.argv[1]).open("x") as f:
        f.write(payload)
    print(result["qualified"])
    for key, value in result["scores"]["analysis90"].items():
        print(
            key,
            value["count"],
            value["outside"],
            value["candidate"]["ratio"]["all"]["fixed"],
        )
        print(
            {
                name: [
                    s["active"]["n"],
                    str(s["meets"]),
                    round(float(s["all"]["case"]["mae"]), 4),
                    round(float(s["all"]["case"]["rmse"]), 4),
                ]
                for name, s in value["candidate"].items()
            }
        )
