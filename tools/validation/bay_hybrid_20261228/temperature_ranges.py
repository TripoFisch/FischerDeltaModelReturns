"""Temperature bands based only on fully elapsed target days.

Always forecast the entire 24 hours, even if a future observation is
missing. A day enters the archive only after it ends. Each prediction
and the baseline share exactly the same support and training period.
"""

import json
import tomllib
import numpy as np
from climate_score import HERE, put, load_year, sun
from climate_memory import make

NAMES = ("site", "group", "mixture")
BASE = ("solar", "seasonal")


def issues(year):
    names, groups, data, base, obs = load_year(year)
    coeff = json.loads((HERE / "climate-coefficients.json").read_text())
    formula = make()
    pred = np.full((*obs.shape[:3], 2), np.nan)
    for i, t in enumerate(sun.ISSUES):
        for j, s in enumerate(names):
            row = base[i, j].reshape(-1, 6)
            if not np.isfinite(row[0, 0]):
                continue
            h = data[s][data[s][:, 0] <= t]
            trial = formula(h, t, coeff[s], row)[:, 1]
            pred[i, j, :, 0] = row[:, 5].reshape(14, 24).mean(1)
            pred[i, j, :, 1] = trial.reshape(14, 24).mean(1)
    support = np.isfinite(obs).sum(3)
    truth = np.where(
        support >= 18, np.nansum(obs, axis=3) / np.maximum(support, 1), np.nan
    )
    return names, groups, pred, truth


def limits():
    f = tomllib.loads(sun.cycles.FISH.read_text())
    return {
        "white": f["white_sturgeon"]["caught_temperature_c"],
        "green": f["green_sturgeon"]["temperature_c"],
    }


def empirical(local, group):
    a, b = len(local), len(group)
    for values, mass in [
        (local, np.full(a, 1.0 / a)),
        (group, np.full(b, 1.0 / b)),
        (np.vstack([local, group]), np.r_[np.full(a, 0.5 / a), np.full(b, 0.5 / b)]),
    ]:
        # Each column represents one forecast. Order each empirical law
        # independently. Tiny rounding errors must not skip a quantile.
        order = np.argsort(values, axis=0)
        cdf = np.cumsum(mass[order], axis=0)
        bounds = [
            values[order[np.argmax(cdf >= p - 1.0e-12, axis=0), [0, 1]], [0, 1]]
            for p in (0.1, 0.9)
        ]
        yield values, mass, np.array(bounds)


def eligible(data):
    return data[np.isfinite(data).all(axis=-1)]


def forecast(past, now, bands):
    rows = []
    for j, p in enumerate(now):
        if not np.isfinite(p).all():
            continue
        local = eligible(past[:, j])
        group = eligible(past)
        if len(local) < 20 or len(group) < 60:
            continue
        bounds = []
        probabilities = []
        for values, mass, interval in empirical(local, group):
            bounds.append(interval + p)
            probabilities.append(
                [
                    mass @ ((values + p >= low) & (values + p <= high))
                    for low, high in bands
                ]
            )
        rows.append((j, len(local), len(group), bounds, probabilities))
    return rows


def predict(p, truth, bands):
    assert len(p) == 142 and np.all(np.diff(sun.ISSUES) == 86400)
    err = truth[..., None] - p
    issued = []
    for i in range(142):
        for d in range(14):
            stop = i - d - 1
            if stop < 20:
                continue
            # For lead d+1, start stop-1 verifies at start i-1.
            assert sun.ISSUES[stop - 1] + (d + 1) * 86400 < sun.ISSUES[i]
            start = max(0, stop - 56)
            rows = forecast(err[start:stop, :, d], p[i, :, d], bands)
            if i in (55, 90, 141):
                changed = err[:, :, d].copy()
                changed[stop:] = 1.0e6
                repeat = forecast(changed[start:stop], p[i, :, d], bands)
                assert len(rows) == len(repeat)
                for a, b in zip(rows, repeat, strict=True):
                    for r, s in zip(a, b, strict=True):
                        np.testing.assert_array_equal(r, s)
            for j, n, m, bounds, probabilities in rows:
                if np.isfinite(truth[i, j, d]):
                    issued.append(
                        (
                            i,
                            d + 1,
                            j,
                            n,
                            m,
                            truth[i, j, d],
                            p[i, j, d],
                            bounds,
                            probabilities,
                        )
                    )
    return [np.asarray(a) for a in zip(*issued, strict=True)]


def metrics(y, lo, hi):
    assert np.all(hi >= lo)
    score = hi - lo + 10 * (np.maximum(lo - y, 0.0) + np.maximum(y - hi, 0.0))
    return dict(
        n=len(y),
        coverage=np.mean((lo <= y) & (y <= hi)),
        width=np.mean(hi - lo),
        score=score.mean(),
    )


def summarize(row, ranges):
    i, d, j, n, m, y, forecasts, bounds, prob = row
    assert n.min() >= 20 and m.min() >= 60
    result = dict(
        n=len(y), n_site=int(n.min()), n_group=int(m.min()), bands={}, windows={}
    )
    for b, mask in [
        ("all", d > 0),
        ("week2", d > 7),
        ("d14", d == 14),
        ("spaced", i % 14 == 0),
    ]:
        result["bands"][b] = {
            k: {
                method: metrics(y[mask], bounds[mask, ix, 0, r], bounds[mask, ix, 1, r])
                for r, method in enumerate(BASE)
            }
            for ix, k in enumerate(NAMES)
        }
    for u, (kind, (a, b)) in enumerate(ranges.items()):
        window = result["windows"][kind] = {}
        for margin in (0.0, 0.3):
            use = (
                np.ones(len(y), bool)
                if not margin
                else (abs(y - a) > margin) & (abs(y - b) > margin)
            )
            inside = (y[use] >= a) & (y[use] <= b)
            outside = int((~inside).sum())
            r = window[str(margin)] = dict(
                n=len(inside), inside=int(inside.sum()), outside=outside
            )
            assert min(r["inside"], outside) >= 20
            for method_index, method in enumerate(BASE):
                z = forecasts[use, method_index]
                fixed = (z >= a) & (z <= b)
                rec = r[method] = dict(hard=float((fixed != inside).mean()))
                for l, k in enumerate(NAMES):
                    p = prob[use, l, u, method_index]
                    assert np.all((-1.0e-12 <= p) & (p <= 1.0 + 1.0e-12))
                    bins = np.minimum(
                        9, np.floor(10 * np.clip(p, 0.0, 1.0) + 1.0e-10).astype(int)
                    )
                    counts = [
                        dict(
                            bin=int(v),
                            n=int(np.sum(bins == v)),
                            stated=float(p[bins == v].mean()),
                            observed=float(inside[bins == v].mean()),
                        )
                        for v in np.unique(bins)
                    ]
                    rec[k] = dict(score=np.mean((p - inside) ** 2), bins=counts)
    return result


def main():
    ranges = limits()
    summary = {}
    for year in (2023, 2024, 2026):
        names, groups, pred, truth = issues(year)
        summary[str(year)] = grouped = {}
        for key, sites in groups.items():
            ix = [names.index(s) for s in sites]
            rows = predict(pred[:, ix], truth[:, ix], list(ranges.values()))
            grouped[key] = summarize(rows, ranges)
            nameset = "issue lead site support pooled truth forecasts intervals probabilities".split()
            np.savez_compressed(
                HERE / f"bands-{year}-{key}.npz",
                names=sites,
                **dict(zip(nameset, rows, strict=True)),
            )
            print(year, key, grouped[key]["n"])
    put("bands-summary.json", dict(ranges=ranges, years=summary))


if __name__ == "__main__":
    main()
