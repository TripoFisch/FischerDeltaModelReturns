"""Four alternatives for uncertain, physically correlated weather forecasts."""

import numpy as np
from temperature_ranges import metrics, limits
from weather_reproduce import ROOT, YEARS, read, put

ARMS = ("weather", "date", "count", "mixture", "energy")


def rank(errors, weights, q):
    order = np.argsort(errors)
    k = np.searchsorted(np.cumsum(weights[order]), q - 1.0e-12)
    return errors[order[k]]


def bands(forecasts, y):
    rows = []
    for d in range(14):
        for i in range(142):
            stop = i - d - 1
            if stop < 20:
                continue
            s = slice(max(0, stop - 56), stop)
            diff = y[s, :, d, None] - forecasts[s, :, d]
            ok = np.isfinite(diff).all(2)
            valid = ok.sum(1)
            nday = np.count_nonzero(valid)
            n = np.sum(valid)
            if n < 60:
                continue
            shared = (1.0 / np.maximum(1, valid)[np.nonzero(ok)[0]]) / nday
            assert np.isclose(sum(shared), 1.0)
            seasonal, weather = diff[ok].T
            q = 0.8 * (1.0 + 1.0 / nday)
            mass = np.full(n, 1.0 / n)
            # A continuous rank correction on each empirical distribution.
            # Compare with the original finite-rank method on exactly n readings.
            base = rank(abs(weather), mass, 0.8 * (1.0 + 1.0 / n))
            earlier = rank(abs(seasonal), mass, 0.8 * (1.0 + 1.0 / n))
            pool = np.r_[seasonal, weather]
            weights = np.tile(mass / 2.0, 2)
            w = np.array(
                [
                    base,
                    rank(abs(weather), shared, q),
                    rank(abs(weather), mass, q),
                    rank(abs(pool), weights, 0.8 * (1.0 + 0.5 / n)),
                    np.hypot(base, earlier) / np.sqrt(2.0),
                ]
            )
            idx = (ok.sum(0) >= 20) & np.isfinite(y[i, :, d])
            if not idx.any():
                continue
            target = y[i, idx, d]
            means = forecasts[i, idx, d, 1]
            assert np.isfinite(means).all()
            p = []
            for lo, hi in RANGES.values():

                def chance(sample, m):
                    x = means[:, None] + np.r_[sample, -sample]
                    return ((x >= lo) & (x <= hi)) @ np.tile(m * 0.5, 2)

                hold = chance(weather, mass)
                equal = chance(pool, weights)
                probs = np.array([hold, chance(weather, shared), hold, equal, equal]).T
                p.append((probs - ((target >= lo) & (target <= hi))[:, None]) ** 2)
            for j, b in enumerate(target):
                rows.append((i, d, b, means[j] - w, means[j] + w, *[r[j] for r in p]))
    return tuple(map(np.array, zip(*rows, strict=True)))


RANGES = limits()


def report():
    data = read("weather-stress.json")
    groups = read("weather-reproduction.json")
    out = {}
    for y in YEARS:
        with np.load(ROOT / f"heat-air-{y}.npz") as z:
            for kind, sites in groups[str(y)]["groups"].items():
                ix = [z["names"].tolist().index(s) for s in sites]
                i, d, truth, lo, hi, white, green = bands(
                    z["forecast"][0][:, ix], z["truth"][:, ix]
                )
                group = f"{y}-{kind}"
                r = out[group] = {}
                for j, name in enumerate(ARMS):
                    result = r[name] = {}
                    base = data[group]["intervals"]
                    for k, use in [("all", d >= 0), ("week2", d >= 7)] + [
                        (str(b), i // 14 == b) for b in range(11)
                    ]:
                        if not use.any():
                            continue
                        a = truth[use]
                        b = lo[use, j]
                        c = hi[use, j]
                        v = metrics(a, b, c)
                        v.update(
                            low=np.sum(a < b),
                            high=np.sum(a > c),
                            white=white[use, j].mean(),
                            green=green[use, j].mean(),
                        )
                        if k in ("all", "week2"):
                            if j == 0:
                                for key, x in base["decay"][k].items():
                                    assert abs(x - v[key]) < 1e-9, (
                                        group,
                                        key,
                                        x,
                                        v[key],
                                    )
                            old = base["seasonal"][k]
                            v["pass"] = (
                                0.75 <= v["coverage"] <= 0.85
                                and v["score"] < old["score"]
                                and v["width"] < old["width"]
                            )
                            v["wins"] = sum(v[band] < old[band] for band in RANGES)
                        result[k] = v
    put("weather-bands.json", out)
    for name in ARMS:
        blocks = [
            (v["coverage"], s, k)
            for s, r in out.items()
            for k, v in r[name].items()
            if k.isnumeric() and v["n"] >= 100
        ]
        a = [
            v for r in out.values() for k, v in r[name].items() if k in ("all", "week2")
        ]
        print(
            name,
            sum(z["pass"] for z in a),
            sum(z["wins"] for z in a),
            [round(float(x(z["coverage"] for z in a)), 5) for x in (min, max)],
            min(blocks),
            out["2024-interior"][name]["6"]["coverage"],
        )


if __name__ == "__main__":
    report()
