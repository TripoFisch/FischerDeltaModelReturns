"""Post-transfer diagnostic. Future release cases are never forecasts."""

import numpy as np

from lateral_route import lower
from route_gauges import days, launch, observations
from route_inputs import CACHE, DATES, rain_dates, read, save


def main():
    fit = read("lag-fit")
    fit["winter"] = read("winter-fit")
    out = {}
    for g in DATES:
        with np.load(CACHE / (g + ".npz")) as z:
            q = z["motion-winter-capped"]
        obs, _ = observations(g)
        daily = days(obs)
        all_errors = {}
        detail = {}
        for i, d in enumerate(DATES[g]):
            if d not in rain_dates(g) or not np.isfinite(q[i]).all():
                continue
            h, x, y, _ = launch(d, obs, daily)
            actual = y[:, 0]
            if not np.isfinite(actual).all() or not np.isfinite(h[-7:, 0]).all():
                continue
            initial = x[0]
            slope = (initial - h[-3, 0]) / 3
            change = np.minimum(np.arange(1, 15), 2) * slope
            past = (np.mean(h[-7:, 0]) - initial) * (1 - np.exp(-np.arange(1, 15) / 3))
            a = {
                "fixed": np.zeros(14),
                "trend": np.clip(change, -0.5 * initial, 0.5 * initial),
                "recent": np.clip(past, -0.5 * initial, 0.5 * initial),
                "future": actual - initial,
                "future_lag": np.r_[0, (actual - initial)[:-1]],
            }
            record = {
                "at_start": float(initial),
                "min": float(actual.min()),
                "max": float(actual.max()),
            }
            for key, delta in a.items():
                bend = np.maximum(0, q[i, :, 0] + delta)
                v, _ = lower(bend, h, x, fit, "capped")
                if key == "fixed":
                    assert np.allclose(v, q[i])
                err = v - y[:, 5:8]
                all_errors.setdefault(key, []).append(err)
                record[key] = np.sqrt(np.nanmean(err**2, axis=0)).tolist()
            detail[d] = record
        result = {}
        for key, v in all_errors.items():
            e = np.stack(v)
            result[key] = {
                "days": int(np.isfinite(e).sum()),
                "mae": float(np.nanmean(abs(e))),
                "rmse": float(np.sqrt(np.nanmean(e**2))),
                "sites": np.sqrt(np.nanmean(e**2, axis=(0, 1))).tolist(),
                "week2": float(np.sqrt(np.nanmean(e[:, 7:] ** 2))),
            }
        out[g] = {"issues": detail, "metrics": result}
        print(g, {k: round(v["rmse"], 1) for k, v in result.items()})
        if g == "test":
            print(detail)
    save("release-check", out)


if __name__ == "__main__":
    main()
