"""Calendar-year heating and lagged hydraulics. No later observation enters any launch."""

import numpy as np

from ah_daily import daily
from ah_source import save

YEARS = (1987, 1988, 1989)
METHODS = ("week", "repeat", "yesterday", "damped", "flow", "asymmetric")


def slopes(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    x = a[ok]
    y = b[ok]
    if len(x) < 20 or np.ptp(x) < 1e-10:
        return None
    return np.dot(x, y) / np.dot(x, x)


def corr(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    x = a[ok]
    y = b[ok]
    valid = len(x) >= 20 and min(np.ptp(x), np.ptp(y)) > 1e-10
    return {"n": ok.sum(), "r": np.corrcoef(x, y)[0, 1] if valid else None}


def stages(q, t):
    x = np.log1p(q)
    dt = np.diff(t)
    dq = np.diff(x)
    return {
        "levels": corr(q, t),
        "difference": corr(np.diff(q), dt),
        "change": corr(dq, dt),
        "flow_first": corr(dq[:-1], dt[1:]),
        "heat_first": corr(dt[:-1], dq[1:]),
    }


def training():
    raw = daily(1987)
    # Only April through July, after retaining enough antecedent days.
    series = raw[(raw["day"] >= "1987-04-01") & (raw["day"] <= "1987-07-31")]
    q = series["q"]
    t = series["maximum"]
    dm = np.diff(t)[1:]
    center = np.median(q[np.isfinite(q)]) if np.isfinite(q).any() else np.nan
    a = np.diff(np.log1p(q))[:-1]
    b = np.diff(2 * (center - q) / (center + q))[:-1]
    params = {
        "reference": center,
        "linear": slopes(a, dm),
        "falling": slopes(np.where(b > 0, b, np.nan), dm),
        "rising": slopes(np.where(b < 0, b, np.nan), dm),
        "counts": [np.isfinite(v).sum() for v in (q, t, dm)],
        "associations": stages(q, t),
    }
    save("training", params)
    return params


def forecast(q, t, p, delay):
    # Arguments contain the site observations only up to the cutoff.
    assert q.shape == t.shape == (14,)
    count = sum(np.isfinite(q))
    if count != 14 or not np.isfinite(t).all():
        return {}
    if any(p[k] is None for k in ("linear", "rising", "falling")):
        return {}
    lead = np.arange(1, 15) + delay
    last = t[-1]
    step = t[-3:].mean() - t[-6:-3].mean()
    change = np.log1p(q[-1]) - np.log1p(q[-2])
    r = p["reference"]
    x = 2 * (r - q[-2:]) / (r + q[-2:])
    derivative = x[-1] - x[-2]
    factor = p["falling"] if derivative > 0 else p["rising"]
    weights = np.cumsum(np.exp(-np.arange(15) / 3.0))[lead - 1]
    return {
        "week": np.full(14, t[-7:].mean()),
        "repeat": t[-7:][(lead - 1) % 7],
        "yesterday": np.full(14, last),
        "damped": last + weights * np.clip(step / 3, -1.0, 1.0),
        "flow": np.full(14, last + np.clip(change * p["linear"], -2.0, 2.0)),
        "asymmetric": np.full(14, last + np.clip(derivative * factor, -2.0, 2.0)),
    }


def score(dates, truth, estimate):
    e = estimate - truth
    valid = np.isfinite(e)
    diff = e[valid]
    return {
        "n": len(diff),
        "distinct_dates": len(np.unique(dates[valid])),
        "rmse": np.sqrt(np.mean(diff**2)) if len(diff) else None,
        "bias": np.mean(diff) if len(diff) else None,
        "mae": np.mean(abs(diff)) if len(diff) else None,
        "hot": ((truth > 20) & valid).sum(),
        "miss": ((truth > 20) & (estimate <= 20) & valid).sum(),
        "false": ((truth <= 20) & (estimate > 20) & valid).sum(),
    }


def evaluate(y, p, delay):
    raw = daily(y)
    indices = np.nonzero((raw["day"] >= f"{y}-05-01") & (raw["day"] <= f"{y}-07-18"))[0]
    future = indices[:, None] + np.arange(14)
    stamps = raw["day"][future]
    t = raw["maximum"]
    q = raw["q"]
    estimates = {k: np.full((len(indices), 14), np.nan) for k in METHODS}
    for n, i in enumerate(indices):
        stop = i - delay
        assert stop <= i and stop >= 14
        out = forecast(q[stop - 14 : stop], t[stop - 14 : stop], p, delay)
        for k, v in out.items():
            estimates[k][n] = v
    target = t[future]
    mask = np.isfinite(np.stack(list(estimates.values()))).all(0)
    truth = np.where(mask, target, np.nan)
    results = {}
    for k, v in estimates.items():
        results[k] = {
            "daily": score(stamps, truth, v),
            "day14": score(stamps[:, -1], truth[:, -1], v[:, -1]),
            "first": score(stamps[:, 6], truth[:, :7].mean(1), v[:, :7].mean(1)),
            "last": score(stamps[:, -1], truth[:, 7:].mean(1), v[:, 7:].mean(1)),
        }
    return {
        "launches": len(indices),
        "available": mask.all(-1).sum(),
        "overlap": results,
    }


def run():
    p = training()
    for year in YEARS:
        data = daily(year)
        z = data[(data["day"] >= f"{year}-04-01") & (data["day"] <= f"{year}-07-31")]
        out = {
            "associations": stages(z["q"], z["maximum"]),
            "previous_day": evaluate(year, p, 0),
            "held_day": evaluate(year, p, 1),
        }
        save(f"skill-{year}", out)


if __name__ == "__main__":
    run()
