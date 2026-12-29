"""Pre-2023 calibration only. No supplemental outcomes."""

from datetime import UTC, datetime

import gauges_rain
import numpy as np
from scipy.optimize import least_squares

from measure_orders import DAY, series
from orders_source import PREVIOUS, RAIN, read, save
from state_orders import metrics

YEARS = tuple(range(2018, 2023))


def river():
    # Existing USGS daily archive. Keep the original approval filter.
    gauges_rain.CACHE = RAIN
    data, flags, _ = gauges_rain.series("fit")
    j = gauges_rain.PROBES.index("KWK")
    return {
        date: v[j]
        for date, v in data.items()
        if date.year in YEARS and np.isfinite(v[j]) and not flags[date][j]
    }


def season(u):
    d = datetime.fromtimestamp(int(u), UTC).date()
    origin = datetime(d.year if d.month >= 10 else d.year - 1, 10, 1).date()
    return (d - origin).days


def window(values):
    # Normalize the moving sum so one missing day does not imply weaker rain.
    ok = np.isfinite(values)
    w = 0.95 ** np.arange(13, -1, -1)
    n = ok.sum(-1)
    value = np.nansum(values * w, axis=-1) / np.maximum(1e-15, (ok * w).sum(-1))
    return np.where(n >= 10, value, np.nan)


def fit():
    by_day = river()
    p95 = float(np.quantile(list(by_day.values()), 0.95))
    calendar = np.full((len(YEARS), 172), np.nan)
    index = np.full_like(calendar, np.nan)
    samples = []
    steps = []
    rates = []
    inputs = []
    for i, y in enumerate(YEARS):
        _, days, _, _ = series("fit-" + str(y))
        inputs.extend(v[0] for v in days["SHA76"].values())
        for d, (limit, _) in days["SHA94"].items():
            j = season(d)
            assert d < datetime(2023, 1, 1, tzinfo=UTC).timestamp()
            calendar[i, j] = limit
            history = np.array(
                [
                    days["SHA76"].get(d - int(t) * DAY, (np.nan,))[0]
                    for t in range(13, -1, -1)
                ]
            )
            index[i, j] = window(history)
        for d, (out, _) in days["KES23"].items():
            dt = datetime.fromtimestamp(d, UTC).date()
            if dt in by_day:
                samples.append((out, by_day[dt]))
            if d - DAY in days["KES23"]:
                steps.append(out - days["KES23"][d - DAY][0])
            rates.append(out)
    # Build a daily empirical curve across training winters, including leap dates.
    normal = np.nanmedian(calendar, axis=0)
    wet = np.log1p(index / 100)
    observed = np.isfinite(wet)
    ref = np.array(
        [np.median(v[np.isfinite(v)]) if np.isfinite(v).any() else 0.0 for v in wet.T]
    )
    a = (wet - ref)[observed]
    b = (calendar - normal)[observed]
    select = np.isfinite(a) & np.isfinite(b)
    wetfit = least_squares(
        lambda x: a[select] * x[0] - b[select],
        [-1e5],
        bounds=(-np.inf, 0),
        loss="soft_l1",
        f_scale=30000,
    )
    assert wetfit.success and len(normal) == 172 and np.isfinite(normal).all()

    outlet, river_v = np.array(samples).T
    scale = least_squares(
        lambda p: p[0] * outlet + p[1] - river_v,
        [1, 0],
        bounds=([0, -np.inf], [np.inf, np.inf]),
        loss="soft_l1",
        f_scale=5.0,
    )
    assert scale.success
    high = np.asarray(steps)
    lim = np.array([np.nanmin(calendar), np.nanmax(calendar)])
    return {
        "years": YEARS,
        "observed_wetness_n": int(select.sum()),
        "wetness_gain": float(wetfit.x[0]),
        "median_curve": normal.tolist(),
        "log_wet": ref.tolist(),
        "limit_range": lim.tolist(),
        "inflow_threshold": np.quantile(inputs, 0.95),
        "river_n": len(by_day),
        "winter_n": len(samples),
        "outlet_threshold": np.quantile(rates, 0.95),
        "river_threshold": p95,
        "downstream": read("lag-fit", PREVIOUS)["q95"],
        "rise_p95": np.quantile(high, 0.95),
        "rise_p99": np.quantile(high[high > 0], 0.99),
        "drop_p99": np.quantile(-high[high < 0], 0.99),
        "river_from_release": scale.x.tolist(),
        "offset": metrics(outlet - river_v),
        "after": metrics(scale.x[0] * outlet + scale.x[1] - river_v),
        "below_five_percent": float(np.mean(abs(outlet - river_v) <= 0.05 * river_v)),
    }


if __name__ == "__main__":
    q = fit()
    save("fit", q)
    print({k: v for k, v in q.items() if k not in ("median_curve", "log_wet")})
