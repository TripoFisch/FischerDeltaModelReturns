"""Recompute paired uncertainty checks from independently reproduced hours."""

import numpy as np
from weather_reproduce import ROOT, read, put, SHIFTS, YEARS
from fdmr_plugins.river_routing.temperature_range import intervals
from temperature_ranges import limits, metrics

METHODS = ("seasonal", "decay")


def summary(z):
    keep = np.isfinite(z).all(-1)
    assert np.array_equal(keep, np.isfinite(z).any(-1))
    values = z[keep]
    return {
        k: dict(
            n=len(x),
            mae=np.mean(abs(x)),
            rmse=np.mean(x * x) ** 0.5,
            p90=np.quantile(abs(x), 0.9),
        )
        for k, x in zip(METHODS, values.T, strict=True)
    }


def stresses(data, codes, check):
    result = {}
    for q, x in zip(SHIFTS, data, strict=True):
        panels = {
            name: summary(x[:, :, d:])
            for name, d in (("whole", 0), ("week2", 7), ("day14", 13))
        }
        sites = {s: summary(x[:, j]) for j, s in enumerate(codes)}
        if q == 0:
            for b, r in panels.items():
                for m, values in r.items():
                    for key, v in values.items():
                        assert abs(v - check["stats"][b][m][key]) < 1.0e-9
        worst = max(
            (v["decay"]["rmse"] / v["seasonal"]["rmse"] - 1.0, s)
            for s, v in sites.items()
        )
        passed = all(
            panels[b]["decay"][f] < panels[b]["seasonal"][f]
            for f in ("mae", "rmse")
            for b in ("whole", "week2")
        )
        passed &= (
            panels["day14"]["decay"]["rmse"] <= panels["day14"]["seasonal"]["rmse"]
        )
        passed &= panels["whole"]["decay"]["p90"] <= panels["whole"]["seasonal"]["p90"]
        result[str(q)] = dict(
            sites=sites,
            worst=worst,
            panels=panels,
            safe=bool(passed and worst[0] <= 0.05),
        )
    return result


def ranges(t, model, y):
    bounds = np.full((*y.shape, 2), np.nan)
    groups = limits()
    prob = {s: np.full_like(y, np.nan) for s in groups}
    for i, now in enumerate(t):
        for d in range(14):
            means = model[i, :, d]
            b = intervals(
                int(now), d + 1, means, t, model[:, :, d], y[:, :, d], replay=True
            )
            bounds[i, :, d] = b
            use = np.isfinite(b[:, 0])
            if not use.any():
                continue
            stop = i - d - 1
            ix = slice(max(0, stop - 56), stop)
            r = y[ix, :, d] - model[ix, :, d]
            r = r[np.isfinite(r)]
            assert len(r) >= 60
            values = means[use, None] + np.r_[r, -r]
            for s, (lo, hi) in groups.items():
                prob[s][i, use, d] = np.mean((values >= lo) & (values <= hi), axis=1)
    usable = np.isfinite(y) & np.isfinite(bounds[..., 0])
    groupscores = {}
    for label, min_day in (("all", 1), ("week2", 8)):
        ok = usable & (np.arange(14) + 1 >= min_day)
        a = y[ok]
        low, high = bounds[ok].T
        stats = groupscores[label] = metrics(a, low, high)
        for s, (lo, hi) in groups.items():
            true = (a >= lo) & (a <= hi)
            assert np.isfinite(prob[s][ok]).all()
            stats[s] = np.mean((prob[s][ok] - true) ** 2)
    return groupscores, usable


def review():
    check = read("weather-daily.json")["results"]
    records = read("weather-reproduction.json")
    arms = read("alternatives-summary.json")["years"]
    out = {}
    for y in YEARS:
        with np.load(ROOT / f"heat-air-{y}.npz") as z:
            for kind, sites in records[str(y)]["groups"].items():
                ix = [z["names"].tolist().index(s) for s in sites]
                key = f"{y}-{kind}"
                e = z["residual"][:, :, ix]
                r = out[key] = dict(shifts=stresses(e, sites, check[key + "-all"]))
                analysis = r["intervals"] = {}
                control = None
                for m, k in enumerate(METHODS):
                    q, support = ranges(
                        z["times"], z["forecast"][0][:, ix][..., m], z["truth"][:, ix]
                    )
                    analysis[k] = q
                    if m:
                        assert np.array_equal(control, support)
                    else:
                        control = support
                        for b, v in q.items():
                            ref = arms[str(y)][kind]["bands"][b]["reflected_group"][
                                "seasonal"
                            ]
                            for j in ("n", "score", "width", "coverage"):
                                assert abs(ref[j] - v[j]) < 1e-9
                print(
                    key,
                    [s for s, row in r["shifts"].items() if not row["safe"]],
                    [
                        (
                            b,
                            round(v["coverage"], 3),
                            round(v["width"], 3),
                            round(v["score"], 3),
                        )
                        for b, v in q.items()
                    ],
                )
    put("weather-stress.json", out)
    pairs = [
        (r["intervals"]["seasonal"][b], r["intervals"]["decay"][b])
        for r in out.values()
        for b in ("all", "week2")
    ]
    print(
        "paired",
        sum(b["n"] for a, b in pairs[::2]),
        [
            (k, sum(b[k] < a[k] for a, b in pairs))
            for k in ("score", "width", "white", "green")
        ],
    )
    print(
        "coverage",
        min(b["coverage"] for a, b in pairs),
        max(b["coverage"] for a, b in pairs),
    )


if __name__ == "__main__":
    review()
