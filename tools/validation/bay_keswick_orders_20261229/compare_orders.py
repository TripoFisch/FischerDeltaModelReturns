"""Matched-support post-lock comparisons. All dates are development here."""

import sys

import numpy as np

from bridge_orders import fit_delays, sample
from forecast_orders import day_fields
from issued_orders import OPEN
from measure_orders import GAGES, extract
from orders_source import read, save
from reach_orders import prior_path
from score_orders import CASES, collect, point
from seal_orders import check
from state_orders import metrics


def score(arr, key, limit, factor=1.0, long=False):
    y = np.stack([v["target"][key] for v in arr.values()]) * factor
    past = np.asarray([v["initial"][key] for v in arr.values()])[:, None]
    pred = {
        m: np.stack([v[key][m] for v in arr.values()])
        for m in next(iter(arr.values()))[key]
    }
    report = {}
    for method, q in pred.items():
        valid = np.isfinite(y) & np.isfinite(q)
        common = np.where(valid, y, np.nan)
        z = q - common
        if long:
            item = point(common, q, limit)
            item["support_by_issue"] = {
                day: int(ok.sum()) for (_, day), ok in zip(arr, valid, strict=True)
            }
            refs = ("hold", "day", "mean", "det")
        else:
            item = {
                "all": metrics(z),
                "week2": metrics(z[:, 7:]),
                "day14": metrics(z[:, 13:]),
            }
            refs = ("hold", "mean")
        for control in refs:
            if control not in pred:
                continue
            pair = np.where(np.isfinite(pred[control]), common, np.nan)
            if long:
                item[control] = {
                    "candidate": point(pair, q, limit),
                    "peer": point(pair, pred[control], limit),
                }
            else:
                item[control] = metrics(pred[control] - pair)
        if long:
            item["segments"] = {
                "first": metrics(z[:, :9]),
                "day10": metrics(z[:, 9]),
                "remaining": metrics(z[:, 9:]),
            }
            if key == "KWK20":
                eligible = np.stack([v["full"] for v in arr.values()])
                item["complete"] = metrics(z[eligible])
                item["complete_hold"] = metrics((pred["hold"] - common)[eligible])
                actual = np.diff(np.hstack((past, y)), axis=1)
                guess = np.diff(np.hstack((past, q)), axis=1)
                have = np.isfinite(guess) & np.isfinite(actual)
                mark = actual >= 103.8764
                event = guess >= 103.8764
                item["rise"] = {
                    "hit": int((have & mark & event).sum()),
                    "miss": int((have & mark & ~event).sum()),
                    "false": int((have & ~mark & event).sum()),
                }
                item["arrival"] = {
                    d: [
                        int(np.argmax(mask)) + 1 if mask.any() else None
                        for mask in (
                            (y[i] >= limit) & valid[i],
                            (q[i] >= limit) & valid[i],
                        )
                    ]
                    for i, (_, d) in enumerate(arr)
                }
        report[method] = item
    return report


def merge(data, fit, local, case):
    river = prior_path(data)
    full = {}
    for (k, d), v in data.items():
        f = day_fields(k, d)
        r, s = sample(v["x"], v["q"], f, fit, local, river)
        check_x = extract(k, d, case, cut=True)[0]
        r2, s2 = sample(check_x, v["q"], f, fit, local, river)
        for a, b in ((r, r2), (s, s2)):
            for n in a:
                assert np.array_equal(a[n], b[n], equal_nan=True)
        row = {
            "KWK20": r,
            "target": v["y"],
            "initial": v["x"]["latest"],
            "full": v["count"]["KWK20"] == 24,
        }
        for i, name in enumerate(GAGES[1:]):
            row[name] = {m: w[:, i] for m, w in s.items()}
        full[k, d] = row
    return full


def run(phase):
    check()
    fit = read("fit")
    weights = fit_delays()
    if phase == "development":
        groups = OPEN
        save("travel-fit", weights)
    elif phase == "challenge":
        groups = ("new",)
        assert weights == read("travel-fit")
    else:
        raise ValueError("Specify development or challenge")
    selected = read("choices")["anticipation"]["method"]
    levels = dict(zip(GAGES, [fit["river_threshold"], *fit["downstream"]], strict=True))

    def collect_case(case):
        return merge(collect(groups, fit, selected, case), fit, weights, case)

    base = collect_case("main")

    def compare(arr, factor=1.0, long=False):
        return {key: score(arr, key, hi, factor, long) for key, hi in levels.items()}

    results = compare(base, long=True)
    save("bridge-" + phase, results)
    print(phase)
    for key in GAGES:
        print(key)
        for method, row in results[key].items():
            if row["all"] is None:
                continue
            support = row["all"]["n"]
            scores = [
                round(row[q]["rmse"], 2) if row[q] else None
                for q in ("all", "week2", "day14")
            ]
            compare_to = "hold" if key == "KWK20" else "mean"
            peer = row[compare_to]["peer"]["all"]
            print(
                method,
                support,
                *scores,
                round(row["all"]["p90"], 2),
                round(peer["rmse"], 2) if peer else None,
            )
    variations = {case: compare(collect_case(case)) for case in CASES[1:]}
    variations["verify_plus"] = compare(base, 1.05)
    variations["verify_minus"] = compare(base, 0.95)
    save("bridge-stress-" + phase, variations)


if __name__ == "__main__":
    run(sys.argv[1])
