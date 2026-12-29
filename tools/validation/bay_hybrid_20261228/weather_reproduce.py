"""Refit and compare the library using the exact historical clock."""

from dataclasses import asdict
from pathlib import Path
import os
import numpy as np
from fdmr_plugins.river_routing import weather_memory as lib
from memory_verify import models
from air_exchange import read, put, early, proxy, DAY, HERE, sun
from daily_weather import YEARS, archive, WEEK, receipt
from air_everyday import change, temperatures
from climate_score import load_year

SHIFTS = (0.0, -0.3, 0.3)
ROOT = Path(os.environ["RESEARCH"]) / "build"


def calibrate(fitted):
    years = (2021, 2022)
    times = [early(y) for y in years]
    history = read("air-history.json")
    air = np.array([(t, proxy(t, history)) for seq in times for t in seq])
    windows = [(ts[0] - DAY, ts[-1]) for ts in times]
    coeff = read("air-weights.json")
    result = {}
    for site, seasonal in fitted.items():
        if seasonal is None:
            assert site not in coeff["sites"]
            result[site] = None
            continue
        obs = []
        for y in years:
            with np.load(HERE / f"climate-{y}.npz") as z:
                obs.append(z[site][:, :2])
        r = lib.calibrate(
            seasonal, np.vstack(obs), air, windows, windows[-1][1], replay=True
        )
        p = coeff["sites"][site]
        np.testing.assert_allclose(
            [*r.air_curve, r.retention, r.gain],
            [*coeff["air"], p["memory"], p["gain"]],
            atol=1.0e-10,
            rtol=0,
        )
        result[site] = r
    put("weather-fits.json", {s: asdict(v) if v else None for s, v in result.items()})
    return result


def vintage(t, records):
    item = records[archive.date(t)]
    if not item["complete"]:
        return None
    issue = item["source_issue"]
    receipt = max(
        item["checks"][str(h)][k]["modified"] for k in ("field", "index") for h in WEEK
    )
    return lib.AirCycle(
        issue,
        receipt,
        tuple((issue + h * 3600, item["checks"][str(h)]["air"]) for h in WEEK),
    )


def replay(y, seasonal, fits):
    coeff = read("climate-coefficients.json")
    records = read(f"air-daily-{y}.json")
    names, groups, inputs, base, obs = load_year(y)
    count = changed = 0
    largest = 0.0
    forecast = np.full((3, *obs.shape[:3], 2), np.nan)
    residual = np.full_like(forecast, np.nan)
    valid = np.isfinite(obs)
    n = valid.sum(-1)
    truth = np.where(n >= 18, np.nansum(obs, -1) / np.maximum(1, n), np.nan)
    for i, tick in enumerate(sun.ISSUES):
        t = int(tick)
        air = vintage(t, records)
        met = temperatures(t, records)
        assert met is not None
        for j, s in enumerate(names):
            row = base[i, j].reshape(336, 6)
            if not np.isfinite(row[0, 0]):
                continue
            all_obs = inputs[s][:, :2]
            history = all_obs[all_obs[:, 0] <= t]
            bad = not np.array_equal(row[:, 4], row[:, 5])
            for a, shift in enumerate(SHIFTS):
                samples = history + [0.0, shift]
                kw = dict(
                    solar=row[:, 5] + shift,
                    cycles=row[:, 2] + shift,
                    suspect=bad,
                    replay=True,
                )
                p = lib.predict(seasonal[s], fits[s], air, samples, t, **kw)
                ref = lib.water.predict(seasonal[s], samples, t, **kw)
                if not a:
                    direct = lib.predict(seasonal[s], fits[s], air, all_obs, t, **kw)
                    np.testing.assert_array_equal(p, direct)
                    target = change(t, history, row, coeff[s], met, s).reshape(336, 4)
                    delta = max(
                        np.max(abs(p - target[:, 3])), np.max(abs(ref - target[:, 2]))
                    )
                    assert delta < 1.0e-9, (s, t, delta)
                    count += 1
                    changed += int(np.max(abs(p - ref)) > 1.0e-9)
                    largest = max(largest, delta)
                arr = np.stack([ref, p], axis=-1).reshape(14, 24, 2)
                forecast[a, i, j] = arr.mean(axis=1)
                r = np.nansum(arr - obs[i, j, :, :, None], axis=1)
                residual[a, i, j] = np.where(
                    n[i, j, :, None] >= 18, r / np.maximum(1, n[i, j, :, None]), np.nan
                )
    mask = np.broadcast_to(np.isfinite(truth)[None, ..., None], residual.shape)
    assert np.array_equal(np.isfinite(residual), mask)
    np.savez(
        ROOT / f"heat-air-{y}.npz",
        forecast=forecast,
        residual=residual,
        truth=truth,
        names=names,
        times=sun.ISSUES,
    )
    return dict(
        cases=count, hours=count * 336, changed=changed, maximum=largest, groups=groups
    )


if __name__ == "__main__":
    assert receipt() == read("weather-choice.json")
    prior = models()
    fits = calibrate(prior)
    report = {}
    for year in YEARS:
        row = report[year] = replay(year, prior, fits)
        print(year, row["cases"], row["changed"], row["maximum"])
    put("weather-reproduction.json", report)
