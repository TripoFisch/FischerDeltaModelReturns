"""Compare alternative heat clocks. Train only on the earlier archive."""

import json
import sys

import numpy as np

from climate_score import HERE, put, run
from heat_climate import DAY, background, daily, forecast, series

CYCLES = ("annualonly", "medianwave", "nolevel")
MODES = ("equal", "confidence", "uncertain", *CYCLES, "double", "twoweek", "inertial")


def learn(observations, base):
    curves = {}
    hs, ds, year = [], [], []
    for y, a in observations.items():
        if not base["support"][str(y)]["qualified"]:
            continue
        end = series(y)
        water = daily(a, end)
        good = np.isfinite(water)
        obs = water[good]
        features = background(end[good] - DAY / 2)
        hs.append(features)
        ds.append(obs)
        curves[y] = np.linalg.lstsq(features, obs, rcond=None)[0]
        year.append((background(end - DAY / 2), water))
    assert len(hs) >= 3
    m, x = np.vstack(hs), np.concatenate(ds)
    np.testing.assert_allclose(
        np.linalg.lstsq(m, x, rcond=None)[0], base["wave"], atol=1e-10
    )
    before = x - m @ base["wave"]
    spread = np.mean(before**2)
    between = np.mean(np.var(m @ np.stack(list(curves.values())).T, axis=1, ddof=1))
    prior = spread / (spread + between)
    own = np.stack(list(curves.values()))
    simple = np.r_[np.linalg.lstsq(m[:, :3], x, rcond=None)[0], 0.0, 0.0]
    center = np.median(own, axis=0)
    targets = np.concatenate([d - w[0] for d, w in zip(ds, own, strict=True)])
    seasonal = np.linalg.lstsq(m, targets, rcond=None)[0]
    seasonal[0] += center[0]
    fitted = {}
    for tag, wave in zip(CYCLES, (simple, center, seasonal), strict=True):
        series_list = [a - b @ wave for b, a in year]
        num = sum(np.nansum(z[1:] * z[:-1]) for z in series_list)
        den = sum(np.nansum(z[:-1][np.isfinite(z[1:])] ** 2) for z in series_list)
        fitted[tag] = {"wave": wave.tolist(), "memory": float(np.clip(num / den, 0, 1))}
    return {"confidence": prior, "spread": spread, "between": between, "cycles": fitted}


def train():
    fit = json.loads((HERE / "climate-coefficients.json").read_text())
    data = {s: {} for s, p in fit.items() if "wave" in p}
    for year in range(2019, 2023):
        with np.load(HERE / f"climate-{year}.npz") as z:
            for s, archive in data.items():
                archive[year] = z[s]
    layers = {s: learn(a, fit[s]) for s, a in data.items()}
    put("climate-sensitivity.json", layers)


def retention(t, r):
    if r <= 0.0:
        return np.where(t > 0.0, 0.0, 1.0)
    u = -t * np.log(r)
    return (1 + u) * np.exp(-u)


def forecast_laws(params, a, t, base, noise):
    guard = base[:, 5, None]
    y = np.repeat(guard, len(MODES), axis=1)
    if "wave" not in params or not np.array_equal(base[:, 4], base[:, 5]):
        return y
    past = t + np.arange(-28, 1) * DAY
    daily_old = daily(a, past)
    if not np.isfinite(daily_old[-1]):
        return y
    normals = forecast(a, t, params, base)[:, 1]
    delta = normals - guard[:, 0]
    y[:, 0] += 0.5 * delta
    y[:, 1] += noise["confidence"] * delta
    history = daily_old - background(past - DAY / 2) @ params["wave"]
    if np.isfinite(history[-28:]).sum() >= 21:
        error = np.nanmean(history[-28:]) ** 2
        y[:, 2] += noise["spread"] / (error + noise["spread"]) * delta

    hours = t + np.arange(1, 337) * 3600.0
    lead = (hours - a[-1, 0]) / DAY
    change = background(hours) - background(a[-1:, 0])
    now = background(np.array([t - DAY / 2]))[0]
    for j, k in enumerate(CYCLES, start=3):
        wave = noise["cycles"][k]["wave"]
        r = noise["cycles"][k]["memory"]
        y[:, j] = (
            base[:, 2] + change @ wave + (r**lead - 1) * (daily_old[-1] - now @ wave)
        )
    one, two = (params["memory"][str(k)][0] for k in (1, 14))
    for j, persistence in enumerate(
        (
            (one**lead + two ** (lead / 14)) / 2,
            two ** (lead / 14),
            retention(lead, one),
        ),
        start=6,
    ):
        assert persistence.min() >= 0 and persistence.max() <= 1
        y[:, j] = base[:, 2] + change @ params["wave"] + (persistence - 1) * history[-1]
    return y


def make():
    climate = json.loads((HERE / "climate-coefficients.json").read_text())
    sensitivity = json.loads((HERE / "climate-sensitivity.json").read_text())
    lookup = {
        tuple(z["wave"]): sensitivity[s] for s, z in climate.items() if "wave" in z
    }
    assert len(lookup) == len(sensitivity)

    def estimate(a, t, params, base):
        return forecast_laws(
            params, a, t, base, lookup.get(tuple(params.get("wave", [])))
        )

    return estimate


if __name__ == "__main__":
    if sys.argv[1:] == ["confirm"]:
        run(2023, make(), MODES, "memory")
    else:
        train()
        for y in (2024, 2026):
            run(y, make(), MODES, "memory")
