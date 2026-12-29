"""Explore the remaining forecast continuations after a failed spring tail test."""

import numpy as np
from air_exchange import read, put
from air_response import air
from spring_clock import STARTS
from spring_test import inputs, sun, load_year, H, DAY, grade, predictions
from extended_heat import later, historical, NAMES


def main():
    raw = read("spring-inputs.json")
    saved = read("spring-thermal.json")
    met = {t: air(t, raw) for t in STARTS}
    assert all(v is not None for v in met.values())
    models = inputs()
    names, groups, records, _, _ = load_year(2026)
    sun.START = STARTS[0]
    sun.LAST = STARTS[-1]
    sun.DAY0 = sun.START - 910 * DAY
    sun.ISSUES = np.array(STARTS)
    solar = sun.solar()
    issued = np.full((len(STARTS), len(names)), np.nan)
    table = {k: dict(v[:, :2]) for k, v in records.items()}
    baseline = np.array(saved["errors"], dtype=float)
    series = np.repeat(baseline[..., 2, None], 5, axis=-1)
    r = historical()
    for i, t in enumerate(STARTS):
        weather = later(t, met, r)
        history = {s: v[v[:, 0] <= t] for s, v in records.items()}
        b, _ = predictions(history, t, i, groups, solar, issued, issued.copy())
        for j, s in enumerate(names):
            _, coef = models[s]
            if (
                not coef
                or not np.array_equal(b[j, :, 4], b[j, :, 5])
                or np.sum(history[s][:, 0] > t - DAY) < 18
            ):
                continue
            a = coef.retention
            heat = np.zeros((15, 5))
            for d in range(6, 15):
                heat[d] = a * heat[d - 1] + coef.gain * weather[d - 6]
            extra = (
                0.5
                * a ** (sun.HOURS[:, None] / 24)
                * np.column_stack(
                    [np.interp(sun.HOURS, np.arange(15) * 24, v) for v in heat.T]
                )
            )
            ok = np.array([u in table[s] for u in t + sun.HOURS * H]).reshape(14, 24)
            series[i, j] += np.sum(
                extra.reshape(14, 24, 5) * ok[:, :, None], 1
            ) / np.maximum(1, ok.sum(1)[:, None])
    np.testing.assert_allclose(series[..., 1], baseline[..., 3], rtol=0, atol=1.0e-9)
    out = {}
    for k, sites in groups.items():
        ix = [names.index(s) for s in sites]
        out[k] = {}
        for j, m in enumerate(NAMES[2:]):
            z = np.concatenate(
                (baseline[:, ix, :, :3], series[:, ix, :, j : j + 1]), axis=-1
            )
            row = out[k][m] = grade(z, sites)
            row["omit"] = [
                grade(np.delete(z, i, axis=0), sites)["checks"]["short"]
                for i in range(len(STARTS))
            ]
            v = row["scores"]
            print(
                k,
                m,
                all(r["safe"] for r in row["checks"].values()),
                round(v["day14"]["smooth"]["rmse"], 5),
                round(v["whole"]["smooth"]["p90"], 5),
                sum(r["safe"] for r in row["omit"]),
            )
    put("spring-alternatives.json", out)


if __name__ == "__main__":
    main()
