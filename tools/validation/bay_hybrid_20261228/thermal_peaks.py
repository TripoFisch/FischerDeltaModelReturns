"""Protect extreme temperatures, partial measurements and indicator hours."""

import numpy as np
from air_everyday import change, temperatures, MODES
from weather_reproduce import YEARS, read, put, ROOT, sun, load_year
from weekly_exposure import BANDS, inside


def rmse(x):
    return np.mean(x * x) ** 0.5


def crest(x):
    top = x == x.max(axis=1, keepdims=True)
    return (top @ np.arange(1.0, 25.0)) / top.sum(1)


def resolved(y, p):
    assert y.shape[1] == 24 and np.isfinite(y).all() and np.isfinite(p).all()
    info = dict(n=len(y), models={}, exposure={})
    for name, x in zip(MODES, p.transpose(2, 0, 1), strict=True):
        info["models"][name] = dict(
            hourly=rmse(x - y),
            high=rmse(x.max(1) - y.max(1)),
            low=rmse(x.min(1) - y.min(1)),
            timing=np.median(abs(crest(x) - crest(y))),
        )
    for s, limits in BANDS.items():
        observed = inside(y, *limits)
        ref = {}
        for k, x in zip(MODES, p.transpose(2, 0, 1), strict=True):
            model = inside(x, *limits)
            ref[k] = dict(
                missed=np.sum(observed & ~model),
                false=np.sum(~observed & model),
                count=np.mean(abs(model.sum(1) - observed.sum(1))),
                daily=np.mean(abs(24 * inside(x.mean(1), *limits) - observed.sum(1))),
            )
        info["exposure"][s] = ref
    return info


def coverage(y, p):
    out = {}
    n = np.isfinite(y).sum(-1)
    for k, m in (("full", n == 24), ("partial", (n >= 18) & (n < 24))):
        r = out[k] = {"n": int(m.sum())}
        if not m.any():
            continue
        sample = y[m]
        daily = np.nanmean(sample, axis=1)
        for name, x in zip(MODES, p[m].transpose(2, 0, 1), strict=True):
            assert np.isfinite(x).all()
            r[name] = dict(
                full=rmse(x.mean(1) - daily),
                paired=rmse(np.nanmean(x - sample, axis=1)),
            )
    return out


def evaluate(year):
    names, groups, records, base, y = load_year(year)
    air = read(f"air-daily-{year}.json")
    coeff = read("climate-coefficients.json")
    p = np.full((*y.shape, 4), np.nan)
    for i, t in enumerate(sun.ISSUES):
        weather = temperatures(t, air)
        for j, s in enumerate(names):
            row = base[i, j].reshape(336, 6)
            if np.isfinite(row[0, 0]):
                h = records[s]
                p[i, j] = change(t, h[h[:, 0] <= t], row, coeff[s], weather, s)
    with np.load(ROOT / f"heat-air-{year}.npz") as ref:
        np.testing.assert_allclose(
            ref["forecast"][0], p.mean(axis=-2)[..., 2:], rtol=0, atol=1.0e-9
        )
    sites = {s: coverage(y[:, j], p[:, j]) for j, s in enumerate(names)}
    panels = {}
    for k, ss in groups.items():
        ids = [names.index(s) for s in ss]
        a, b = y[:, ids], p[:, ids]
        r = panels[k] = dict(support=coverage(a, b))
        for lead, d in (("whole", 0), ("week2", 7), ("last", 13)):
            ok = np.isfinite(a).all(-1) & (np.arange(14) >= d)
            q = r[lead] = resolved(a[ok], b[ok])
            q["stations"] = {s: int(ok[:, j].sum()) for j, s in enumerate(ss)}
    return dict(groups=panels, sites=sites)


if __name__ == "__main__":
    out = {y: evaluate(y) for y in YEARS}
    put("weather-hourly.json", out)
    sets = [v for r in out.values() for v in r["groups"].values()]
    rows = [v[label] for v in sets for label in ("whole", "week2", "last")]
    print(
        "coverage",
        [(n, sum(v["support"][n]["n"] for v in sets)) for n in ("full", "partial")],
    )
    for field in ("hourly", "high", "low", "timing"):
        print(
            field,
            sum(
                x["models"]["decay"][field] <= x["models"]["seasonal"][field]
                for x in rows
            ),
        )
    for fish in BANDS:
        p = [v["exposure"][fish] for v in rows]
        print(
            fish,
            *[
                sum(x["decay"][k] <= x["seasonal"][k] for x in p)
                for k in ("count", "missed", "false")
            ],
            sum(x["decay"]["count"] <= x["decay"]["daily"] for x in p),
        )
    partial = [
        v["partial"]
        for r in out.values()
        for v in r["sites"].values()
        if v["partial"]["n"]
    ]
    for k in ("paired", "full"):
        ratios = [v["decay"][k] / v["seasonal"][k] for v in partial]
        print(k, len(partial), max(ratios), sum(a > 1.05 for a in ratios))
    print(
        "reversals",
        sum(
            (v["decay"]["paired"] - v["seasonal"]["paired"])
            * (v["decay"]["full"] - v["seasonal"]["full"])
            < 0
            for v in partial
        ),
    )
