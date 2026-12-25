"""Replay the release implementation with the runner's 15-minute tide products."""

import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from confirm import NEW, jobs
from fetch import SITES, download, iso
from puget import compare, interpolate, last, series
from support import save, stamp


def requests():
    for key, url, params in jobs():
        if key.endswith("predictions"):
            yield "q" + key, url, dict(params, interval="15")


def evaluate(m):
    from fdmr_runner.gauge_forecast import fit, predict

    a = m + "01"
    time = stamp(iso(m + "05")) + np.arange(336) * 3600
    forecasts = {}
    result = []
    for s in SITES:
        obs = series(a, s, "water_level")
        t, v = np.asarray(obs).T
        p, y = np.asarray(series("q" + a, s, "predictions")).T
        err = v - predict(p, y, t)
        for wait in (30, 60, 90):
            issue = time[0] + 3600 * np.arange(-3, len(time) - 1)
            values = []
            for u in issue:
                f = fit(t, err, u - wait * 60, u + 3600 * np.arange(1, 4))
                values.append((f[0], f[1]) if f else (np.full(3, np.nan), np.nan))
            tide = predict(p, y, time)
            band = np.array([z[0] for z in values])
            residual = np.array([z[1] for z in values])
            if s == SITES[0]:
                forecasts[wait] = residual
                continue
            for h in (1, 2, 3):
                k = slice(3 - h, 3 - h + len(time))
                delta = band[k, h - 1] + (residual[k] + forecasts[wait][k]) / 2
                _, hold = last(obs, time - 3600 * h - wait * 60)
                row = compare(interpolate(obs, time, 0), tide, delta, hold)
                result.append(
                    dict(station=s, date=iso(m + "05"), lead=h, delay=wait, **row)
                )
    return result


if __name__ == "__main__":
    if "fetch" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(download, requests()))
    else:
        rows = [r for m in NEW for r in evaluate(m)]
        tests = [r for r in rows if r["delay"] <= 60]
        print(
            len(tests),
            sum(r["passes"] for r in tests),
            min(r["coverage"] for r in tests),
        )
        save(
            "release",
            {
                "total": len(tests),
                "passed": sum(r["passes"] for r in tests),
                "scores": rows,
            },
        )
