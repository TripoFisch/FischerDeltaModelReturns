"""Compare gap methods before the forecast transfer."""

import sys

import numpy as np

from tg_data import SITES, YEARS, archive, check, read, save
from tg_gap import LIMITS, METHODS, cover, errors, model, single, tests


def patterns(y, m):
    t, d, f = archive(y)
    missing = ~np.isfinite(d)
    n = missing.sum(-1)
    all_sites = missing.sum(1)
    report = {
        "hours": len(t) * 24,
        "sites": {},
        "joint": np.bincount(all_sites.ravel(), minlength=10),
    }
    for i, s in enumerate(SITES):
        x = d[:, i]
        complete = n[:, i] == 0
        isolated = n[:, i] == 1
        hours = x[complete].argmax(-1)
        bad = np.nonzero(missing[isolated, i])[1]
        hottest = int(np.argmax(m[s]["profile"]))
        delta = (np.arange(24) - hottest + 12) % 24 - 12
        report["sites"][s] = {
            "complete": complete.sum(),
            "single": isolated.sum(),
            "many": (n[:, i] >= 2).sum(),
            "missing": missing[:, i].sum(0),
            "flagged": f[:, i].sum(0),
            "shared": (missing[:, i] & (all_sites >= 2)).sum(),
            "peak": np.bincount(hours, minlength=24),
            "isolated": np.bincount(bad, minlength=24),
            "prior_peak_slot": hottest,
            "near_prior_peak": (abs(delta[bad]) <= 2).sum(),
        }
    return report


def trials(y, m):
    _, d, _ = archive(y)
    results = {}
    intervals = {}
    for i, s in enumerate(SITES):
        results[s], intervals[s] = tests(d[:, i], m[s])
    errors = {}
    for k in METHODS:
        errors[k] = {}
        for group in ("all", "peak", "edge"):
            rows = [g[k][group] for g in results.values() if g[k][group]["n"]]
            errors[k][group] = {
                "n": sum(v["n"] for v in rows),
                "equal_mae": np.mean([v["mae"] for v in rows]),
                "large": sum(v["large"] for v in rows),
            }
    spans = {}
    for k in LIMITS:
        spans[k] = {}
        for group in ("all", "peak", "edge", "interior"):
            rows = [v[k][group] for v in intervals.values()]
            top = {
                name: sum(v[name] for v in rows)
                for name in ("n", "supported", "covered", "narrow", "narrow_hit")
            }
            spans[k][group] = top
    out = {
        "patterns": patterns(y, m),
        "errors": errors,
        "spans": spans,
        "sites": results,
        "limits": intervals,
    }
    save(f"omissions-{y}", out, True)
    return out


def select():
    check("pre")
    m = model()
    save("fits", m, True)
    save("patterns-2021", patterns(2021, m), True)
    scores = trials(2022, m)
    point = min(METHODS, key=lambda k: scores["errors"][k]["peak"]["equal_mae"])
    candidates = [
        k
        for k in LIMITS
        if scores["spans"][k]["peak"]["covered"]
        >= 0.99 * scores["spans"][k]["peak"]["n"]
    ]
    bracket = (
        max(candidates, key=lambda k: scores["spans"][k]["all"]["narrow"])
        if candidates
        else "max_slope"
    )
    save(
        "gap-choice", {"point": point, "bracket": bracket, "eligible": candidates}, True
    )
    print(point, bracket, candidates)


def repeat(y, m, k, point):
    _, d, _ = archive(y)
    result = {}
    for i, s in enumerate(SITES):
        x = d[:, i]
        weeks = np.lib.stride_tricks.sliding_window_view(x, 7, axis=0).swapaxes(1, 2)
        intact = np.isfinite(weeks).all((-2, -1))
        weeks = weeks[intact]
        high = weeks.max(-1)
        ref = high.mean(-1)
        cm = np.full(high.shape, 15, int)
        gaps = np.array(m[s]["gaps"])
        steps = np.nonzero(intact)[0][:, None] + np.arange(7)
        # A repeated day gets the same missing slot in every overlapping week.
        repeated = gaps[steps % len(gaps)]
        result[s] = {}
        for name, idx in {
            "peak": weeks.argmax(-1),
            "afternoon": cm,
            "replayed": repeated,
        }.items():
            point_value = np.empty_like(high)
            observed = np.empty_like(high)
            bounds = np.empty(high.shape + (2,))
            for j in np.unique(idx):
                ok = idx == j
                v, b = single(weeks[ok], int(j), m[s])
                point_value[ok] = v[point]
                observed[ok] = v["observed"]
                bounds[ok] = b[k]
            daily_narrow = ((bounds[..., 1] - bounds[..., 0]) <= 0.1 + 1e-10).all(-1)
            projected = bounds.mean(1)
            result[s][name] = {
                "recovered": errors(point_value.mean(-1) - ref),
                "observed": errors(observed.mean(-1) - ref),
                "coverage": cover(projected, ref),
                "daily_narrow": cover(projected[daily_narrow], ref[daily_narrow]),
            }
    save(f"repeated-{y}", result, True)


def main():
    select()
    if sys.argv[1:] == ["select"]:
        return
    assert sys.argv[1:] == ["later"]
    m = read("fits")
    selected = read("gap-choice")
    for y in YEARS[2:]:
        trials(y, m)
        repeat(y, m, selected["bracket"], selected["point"])


if __name__ == "__main__":
    main()
