"""Rating diagnostics on the original approved years, including simultaneous field totals."""

from itertools import combinations
import numpy as np
from scipy.optimize import isotonic_regression
from archives import BASE, read, digest, emit, source
from california import ZONES


def fit(h, q):
    h, q = np.asarray(h), np.asarray(q)
    assert (
        len(h) >= 2 and np.isfinite(h).all() and np.isfinite(q).all() and (q >= 0).all()
    )
    xx, ix, n = np.unique(h, return_inverse=True, return_counts=True)
    v = np.bincount(ix, weights=np.log1p(q)) / n
    yy = isotonic_regression(v, weights=n).x
    assert np.all(np.diff(yy) >= 0)
    return xx, yy


def evaluate(profile, h):
    x, y = profile
    return dict(
        value=float(np.expm1(np.interp(h, x, y))),
        clamp=bool(h < x.min() or h > x.max()),
    )


def checks():
    test = fit([1.0, 1.0, 2.0, 3.0], [0.0, 0.0, 3.0, 1.0])
    predicted = [evaluate(test, k)["value"] for k in [-1.0, 1.0, 1.5, 2.0, 3.0, 4.0]]
    assert (
        predicted[0] == predicted[1] == 0.0
        and np.all(np.diff(predicted) >= 0)
        and predicted[4] == predicted[5]
    )
    assert evaluate(test, -1.0)["clamp"] and not evaluate(test, 2.0)["clamp"]
    return True


def score(rows, method, target):
    used = [r for r in rows if target in r]
    expected = np.array([r[target] for r in used])
    found = np.array([r[method]["value"] for r in used])
    if not len(used):
        return dict(n=0)
    absolute = abs(found - expected)
    relative = absolute / np.maximum(10.0, expected)
    switches = {
        str(k): int(np.sum((found > k) != (expected > k))) for k in (50, 100, 250, 500)
    }
    return dict(
        n=len(used),
        clamp=sum(v[method]["clamp"] for v in used),
        switches=switches,
        median_relative=float(np.median(relative)),
        median_absolute=float(np.median(absolute)),
        worst_relative=float(max(relative)),
        bias=float(np.median(found - expected)),
    )


def one(when, observed, zone):
    training = {k: r for k, r in observed.items() if k[:4] != when}
    test = {k: r for k, r in observed.items() if k[:4] == when and r[zone]["supported"]}
    assert not set(test) & set(training)
    if when == "2023":
        assert max(training) < min(test)
    direct = source("widths.json")["measured"]
    field = [r for k, r in direct.items() if k[:4] != when]
    official = fit(
        [r["h"] for r in training.values()], [r["q"] for r in training.values()]
    )
    onsite = fit([r["stage"] for r in field], [r["discharge"] for r in field])
    alt = fit(
        [r["h"] for r in reversed(training.values())],
        [r["q"] for r in reversed(training.values())],
    )
    assert all(np.allclose(a, b) for a, b in zip(alt, official))
    results = {}
    for when, case in test.items():
        data = case[zone]
        h = data["stage"]
        row = results[when] = dict(
            stage=h,
            delta=h - case["h"],
            federal=case["q"],
            state=dict(value=data["discharge"], clamp=False),
            archive=evaluate(official, h),
            survey=evaluate(onsite, h),
        )
        if when in direct:
            row.update(field=direct[when]["discharge"], rated=direct[when]["rated"])
    return results


def run():
    p = BASE / "support.json"
    obs = read(p)["time_series"]
    result = dict(src=digest(p), checks=checks(), clocks={})
    for zone in ZONES:
        cases = {
            k: r
            for year in ("2017", "2019", "2023")
            for k, r in one(year, obs, zone).items()
        }
        near = []
        for a, b in combinations(sorted(cases), 2):
            x, y = cases[a], cases[b]
            if abs(x["stage"] - y["stage"]) <= 0.03:
                near.append(
                    dict(
                        pair=[a, b],
                        dh_m=x["stage"] - y["stage"],
                        dq_m3s=x["federal"] - y["federal"],
                    )
                )
        out = result["clocks"][zone] = dict(
            cases=cases, pairs=near, metrics={}, passes=[]
        )
        for subset in (
            "all",
            "2017",
            "2019",
            "2023",
            "good",
            "poor",
            "close_stage",
            "high",
            "low",
        ):
            rows = [
                r
                for k, r in cases.items()
                if subset == "all"
                or k.startswith(subset)
                or (
                    subset == "good" and r.get("rated") in ("Fair", "Good", "Excellent")
                )
                or (subset == "poor" and r.get("rated") == "Poor")
                or (subset == "close_stage" and abs(r["delta"]) <= 0.03)
                or (subset == "high" and r["federal"] > 100.0)
                or (subset == "low" and r["federal"] <= 100.0)
            ]
            out["metrics"][subset] = {
                target: {
                    method: score(rows, method, target)
                    for method in ("state", "archive", "survey")
                }
                for target in ("federal", "field")
            }
        for method in ("archive", "survey"):
            eligible = True
            for year in ("2017", "2019", "2023"):
                r = out["metrics"][year]["federal"]
                eligible &= (
                    r[method]["median_relative"] < r["state"]["median_relative"]
                    and r[method]["switches"]["100"] <= r["state"]["switches"]["100"]
                )
            if eligible:
                out["passes"].append(method)
    return result


if __name__ == "__main__":
    r = run()
    for slot, v in r["clocks"].items():
        print(slot, v["passes"], len(v["pairs"]))
        for year, key in v["metrics"].items():
            print(
                year,
                {
                    k: [
                        a.get("n"),
                        round(a.get("median_relative", 0), 3),
                        a.get("switches", {}).get("100"),
                        a.get("clamp"),
                    ]
                    for k, a in key["federal"].items()
                },
            )
    emit(r, "rating")
