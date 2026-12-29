"""Station responses to different combinations of the same air grid."""

from itertools import combinations
import numpy as np
from native_air import DEFAULT
from air_exchange import read, put, background, early, daily, sun, DAY, HERE
from daily_weather import YEARS, WEEK, archive, ORIGINS
from climate_score import load_year
from weather_reproduce import ROOT

MATRICES = {
    "original": DEFAULT[:, None],
    "grid": np.eye(4),
    "longitude": np.array([[0.5, 0.0], [0.0, 0.5], [0.5, 0.0], [0.0, 0.5]]),
    "average": np.ones((4, 1)) / 4.0,
}
NAMES = (*MATRICES, "blend")


def fit(x, y):
    # The solution is either interior to one of the nonnegative
    # faces or on its sum-to-one boundary. Include the zero vector.
    n = x.shape[1]
    options = [np.zeros(n)]
    for j in range(1, n + 1):
        for idx in combinations(range(n), j):
            proj = np.eye(n)[list(idx)]
            a = x[:, idx]
            v = np.linalg.lstsq(a, y, rcond=None)[0]
            if min(v) >= 0 and sum(v) <= 1.0:
                options.append(v @ proj)
            u = np.linalg.lstsq(a[:, :-1] - a[:, [-1]], y - a[:, -1], rcond=None)[0]
            if min(u, default=0.0) >= 0 and sum(u) <= 1.0:
                options.append(np.r_[u, 1.0 - sum(u)] @ proj)
    w = min(options, key=lambda v: np.linalg.norm(y - x @ v))
    assert w.min() >= 0 and w.sum() <= 1.0 + 1.0e-12
    return w


def proxy(year):
    raw = read(f"native-air-{year}.json")
    old = year < 2023
    h = WEEK[:3] if old else WEEK
    times = np.array(early(year) if old else ORIGINS[year])
    vals = []
    for t in times:
        row = raw[archive.date(int(t))]
        vals.append(
            np.array([row.get(str(hour), [np.nan] * 4) for hour in h])
            .reshape(-1, 3, 4)
            .mean(1)
        )
    return times, np.stack(vals)


def calibrate(years):
    control = read("air-weights.json")
    c = read("climate-coefficients.json")
    obs = {s: [] for s in control["sites"]}
    periods = []
    for year in years:
        t, air = proxy(year)
        basis = background(t - DAY / 2)
        periods.append((basis, air[:, 0]))
        with np.load(HERE / f"climate-{year}.npz") as z:
            for s in obs:
                obs[s].append(daily(z[s], t) - basis @ c[s]["wave"])
    curve = np.vstack([b for b, _ in periods])
    weather = np.vstack([a for _, a in periods])
    ok = np.isfinite(weather).all(1)
    ref = np.linalg.lstsq(curve[ok], weather[ok], rcond=None)[0]
    sites = {}
    for s, years_data in obs.items():
        together = np.vstack(
            [
                np.column_stack((v[:-1], (a - b @ ref)[1:], v[1:]))
                for v, (b, a) in zip(years_data, periods, strict=True)
            ]
        )
        used = together[np.isfinite(together).all(1)]
        if len(used) < 150:
            continue
        row = sites[s] = dict(n=len(used))
        for name, m in MATRICES.items():
            coeff = fit(np.column_stack((used[:, 0], used[:, 1:5] @ m)), used[:, 5])
            row[name] = dict(memory=coeff[0], gain=(m @ coeff[1:]).tolist())
            if len(years) == 2 and name == "original":
                old = control["sites"][s]
                assert len(used) == old["n"]
                np.testing.assert_allclose(
                    [coeff[0], coeff[1]],
                    [old["memory"], old["gain"]],
                    atol=1e-10,
                    rtol=0,
                )
    return dict(sites=sites, curve=ref.tolist())


def predict(y, model):
    t, air = proxy(y)
    names, groups, data, base, obs = load_year(y)
    coeff = read("climate-coefficients.json")
    assert np.array_equal(t, sun.ISSUES)
    with np.load(ROOT / f"heat-air-{y}.npz") as z:
        earlier = z["residual"][0, ..., 1]
    residual = np.repeat(earlier[..., None], len(NAMES), axis=-1)
    rows = 0
    for i, start in enumerate(t):
        flux = (
            air[i, 1:]
            - background(start + np.arange(1, 6) * DAY - DAY / 2) @ model["curve"]
        )
        for j, s in enumerate(names):
            if s not in model["sites"]:
                continue
            row = base[i, j].reshape(336, 6)
            if not np.isfinite(row[0, 0]) or not np.array_equal(row[:, 4], row[:, 5]):
                continue
            h = data[s]
            recent = h[(h[:, 0] <= start) & (h[:, 0] > start - DAY)]
            if len(recent) < 18:
                continue
            anchor = recent[-1, 0]
            wave = (
                background(np.r_[start - DAY / 2, anchor, start + sun.HOURS * 3600])
                @ coeff[s]["wave"]
            )
            initial = recent[:, 1].mean() - wave[0]
            predicted = []
            for m in MATRICES:
                p = model["sites"][s][m]
                rate = p["memory"]
                flow = flux @ p["gain"]
                pulse = np.zeros(15)
                for day in range(1, 15):
                    pulse[day] = rate * pulse[day - 1] + (
                        flow[day - 1] if day <= 5 else 0.0
                    )
                force = np.interp(sun.HOURS, np.arange(15) * 24, pulse)
                trend = (
                    wave[2:]
                    - wave[1]
                    + initial
                    * (rate ** (sun.HOURS / 24 + (start - anchor) / DAY) - 1.0)
                )
                predicted.append((row[:, 2] + trend + force, rate))
            from climate_memory import make

            ref = make()(h[h[:, 0] <= start], start, coeff[s], row)[:, 1]
            forecasts = [
                ref + 0.5 * r ** (sun.HOURS / 24.0) * (v - ref) for v, r in predicted
            ]
            forecasts.append(0.5 * (forecasts[0] + forecasts[1]))
            valid = np.isfinite(obs[i, j]).sum(1)
            trial = np.array(forecasts).T.reshape(14, 24, -1)
            diff = np.nansum(trial - obs[i, j, :, :, None], axis=1)
            residual[i, j] = np.where(
                valid[:, None] >= 18, diff / np.maximum(1, valid[:, None]), np.nan
            )
            rows += 1
    np.testing.assert_allclose(earlier, residual[..., 0], atol=1e-9, rtol=0)
    print(y, rows)
    return {
        label: report(residual[:, [names.index(s) for s in sites]], sites)
        for label, sites in groups.items()
    }


def report(a, sites):
    def metrics(x):
        z = x[np.isfinite(x[..., 0])]
        assert np.isfinite(z).all()
        return {
            k: dict(
                n=len(y),
                rmse=np.mean(y * y) ** 0.5,
                mae=np.mean(abs(y)),
                p90=np.quantile(abs(y), 0.9),
            )
            for k, y in zip(NAMES, z.T, strict=True)
        }

    bands = {
        b: metrics(a[:, :, i:]) for b, i in (("whole", 0), ("week2", 7), ("day14", 13))
    }
    local = {s: metrics(a[:, j]) for j, s in enumerate(sites)}
    checks = {}
    for k in NAMES[1:]:
        worse = max(
            (m[k]["rmse"] / m["original"]["rmse"] - 1, s) for s, m in local.items()
        )
        checks[k] = dict(
            worst=worse,
            passed=worse[0] <= 0.05
            and all(
                bands[b][k][q] < bands[b]["original"][q]
                for b in ("whole", "week2")
                for q in ("rmse", "mae")
            )
            and bands["day14"][k]["rmse"] <= bands["day14"]["original"]["rmse"]
            and bands["whole"][k]["p90"] <= bands["whole"]["original"]["p90"],
        )
    return dict(bands=bands, stations=local, checks=checks)


def run():
    fit = calibrate((2021, 2022))
    single = [calibrate([y]) for y in (2021, 2022)]
    same = []
    for s in fit["sites"]:
        weights = [
            x["sites"].get(s, {}).get("grid", {}).get("gain", [0.0] * 4) for x in single
        ]
        if min(map(sum, weights)) > 0 and np.argmax(weights[0]) == np.argmax(
            weights[1]
        ):
            same.append(s)
    put("spatial-fits.json", dict(pooled=fit, single=single, same=same))
    print("stable", same)

    result = {f"{year}-{k}": r for year in YEARS for k, r in predict(year, fit).items()}
    put("spatial-scores.json", result)
    for m in NAMES[1:]:
        rt = [v["bands"]["whole"] for v in result.values()]
        print(
            m,
            sum(v["checks"][m]["passed"] for v in result.values()),
            np.mean([v[m]["rmse"] / v["original"]["rmse"] - 1.0 for v in rt]),
        )


if __name__ == "__main__":
    run()
