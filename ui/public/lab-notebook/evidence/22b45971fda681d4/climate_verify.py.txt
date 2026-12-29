"""Independently reproduce the primary correction, support and temperature flags."""

import json

import numpy as np

from climate_freeze import verify
from climate_memory import make
from climate_score import HERE, load_year, put, sun
from heat_climate import DAY, background
from thermal_scores import windows


def reproduce(t, history, coeff, spread, row):
    clean = row[:, 5]
    if "wave" not in coeff or not np.array_equal(clean, row[:, 4]):
        return clean
    recent = history[history[:, 0] > t - DAY]
    if len(recent) < 18:
        return clean
    wave = np.array(coeff["wave"])
    anchor = recent[-1, 0]
    q = t + sun.HOURS * 3600
    clocks = np.r_[t - DAY / 2, anchor, q]
    origin, start, *later = background(clocks) @ wave
    anomaly = recent[:, 1].mean() - origin
    forget = 1 - np.power(coeff["memory"]["1"][0], (q - anchor) / DAY)
    trend = np.asarray(later) - start - forget * anomaly
    weight = 1 / (1 + spread["between"] / spread["spread"])
    return clean + weight * (row[:, 2] + trend - clean)


def check(year):
    names, groups, data, base, obs = load_year(year)

    def get(k):
        return json.loads((HERE / k).read_text())

    coeff = get("climate-coefficients.json")
    spread = get("climate-sensitivity.json")
    scores = get(f"memory-{year}-scores.json")
    flags = get(f"memory-{year}-flags.json")
    formula = make()
    forecasts = np.full_like(obs, np.nan)
    trials = 0
    for i, t in enumerate(sun.ISSUES):
        for j, s in enumerate(names):
            row = base[i, j].reshape(-1, 6)
            if np.isfinite(row[0, 0]):
                h = data[s][data[s][:, 0] <= t]
                assert h[-1, 0] <= t
                test = reproduce(t, h, coeff[s], spread.get(s), row)
                np.testing.assert_allclose(
                    test, formula(h, t, coeff[s], row)[:, 1], atol=1.0e-10, rtol=0
                )
                forecasts[i, j] = test.reshape(14, 24)
                trials += 1
    results = {"cases": trials}
    for g, sites in groups.items():
        arms = ["guard", "confidence"]
        picks = [names.index(s) for s in sites]
        rows = obs[:, picks]
        eligible = np.sum(np.isfinite(rows), axis=-1) >= 18
        actual = rows[eligible]
        y = np.stack(
            (base[..., 5][:, picks][eligible], forecasts[:, picks][eligible]), -1
        )
        y[~np.isfinite(actual)] = np.nan
        err = y - actual[..., None]
        lead = np.nonzero(eligible)[2] + 1
        audit = results[g] = {}
        for k in ("all", "first", "second", "14"):
            lo, hi = sun.BANDS[k]
            ok = (lead >= lo) & (lead <= hi)
            truth = np.nanmean(actual[ok], axis=1)
            pred = np.nanmean(y[ok], axis=1)
            e = scores[g]["all"][k]
            assert e["days"] == len(truth)
            for j, name in enumerate(arms):
                for mode, v in (
                    ("daily", pred[:, j] - truth),
                    ("hourly", err[ok, :, j]),
                ):
                    np.testing.assert_allclose(
                        np.sqrt(np.nanmean(v * v)), e[mode][name]["rms"], atol=1.0e-10
                    )
                    np.testing.assert_allclose(
                        np.nanmean(abs(v)), e[mode][name]["mae"], atol=1.0e-10
                    )
            block = audit[k] = {}
            for fish, d in windows(truth, pred, arms).items():
                plain = flags[g][k][fish]["0.0"]
                assert all(plain["rows"][a] == d["0.0"]["rows"][a] for a in arms)
                a, b = plain["interval"]
                use = (abs(truth - a) > 0.5) & (abs(truth - b) > 0.5)
                block[fish] = {
                    "raw": d["0.0"],
                    "away": windows(truth[use], pred[use], arms)[fish]["0.0"],
                }
    put(f"climate-verified-{year}.json", results)
    print(year, trials)


if __name__ == "__main__":
    verify()
    for y in (2024, 2026, 2023):
        check(y)
