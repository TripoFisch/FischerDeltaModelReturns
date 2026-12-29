"""After the 2026 opening, compare six-source timing and forecast fallbacks."""

from datetime import timedelta

import gauges_rain as rain
import numpy as np
from scipy.optimize import least_squares

from forecast_orders import DAYS, WAVE, delay, limits, response
from orders_source import RAIN
from reach_orders import prepare, route
from state_orders import metrics


def fit_delays():
    rain.CACHE = RAIN
    data, flags, _ = rain.series("fit")
    assert rain.PROBES == ["KWK", "Clear", "Cow", "Cottonwood", "Battle", "BND"]
    valid = {
        d: v
        for d, v in data.items()
        if d.year <= 2022
        and np.isfinite(v).all()
        and not np.any(flags[d])
        and (d.month in (12, 1, 2) or (d.month == 11 and d.day >= 10))
    }
    pairs = np.array(
        [
            (valid[d - timedelta(days=1)], v)
            for d, v in valid.items()
            if d - timedelta(days=1) in valid
        ]
    )
    prev, now = pairs.transpose(1, 0, 2)
    residual = now[:, -1] - now[:, :5].sum(1)
    change = prev[:, :5] - now[:, :5]
    waves = {
        "now": np.array([WAVE, 0, 0, 0, 0]),
        "half": np.array([WAVE, *([WAVE / 2] * 4)]),
    }
    estimates = {}
    for name, i in (("four", 1), ("five", 0)):
        x = change[:, i:]
        y = residual - change[:, :i] @ waves["now"][:i]
        # The nuisance intercept absorbs persistent, unmetered lateral flow.
        # It is never added to the supplied fifth runoff series.
        guess = np.r_[waves["half"][i:], np.median(y)]
        z = least_squares(
            lambda b, x=x, y=y: x @ b[:-1] + b[-1] - y,
            guess,
            bounds=(np.r_[np.zeros(5 - i), -np.inf], np.r_[np.ones(5 - i), np.inf]),
            loss="soft_l1",
            f_scale=10,
        )
        assert z.success
        waves[name] = np.r_[waves["now"][:i], z.x[:-1]]
        estimates[name] = {"intercept": float(z.x[-1]), "error": metrics(z.fun)}
    return {
        "pairs": len(pairs),
        "training": estimates,
        "lags": {k: v.tolist() for k, v in waves.items()},
    }


def forward(v, frac):
    # Before lead one hold the first supplied value for the local boundary.
    return v + frac * (np.r_[v[0], v[:-1]] - v)


def inferred(f, w):
    background = f[:, 6].copy()
    for i, lag in enumerate(w[1:]):
        background += forward(f[:, 2 + i], lag)
    raw = f[:, 7] - background
    return (
        background,
        np.maximum(0, raw),
        np.maximum(0, raw + w[0] * np.r_[np.diff(raw), 0]),
    )


def missing(x, outlet):
    offset = x["recent"]["KWK20"][-7:] - x["recent"]["KES23"][-7:]
    if np.isfinite(offset).sum() >= 2:
        return np.maximum(0, outlet + np.nanmedian(offset))
    return np.full(14, np.nan)


def source(f, method):
    mean = f["hefs"].mean(-1)
    direct = f["det"][:, :, 0]
    valid = np.isfinite(direct).all(1)
    supported = int(valid.sum())
    assert valid[:supported].all() and supported == 9
    if method == "mean":
        return mean
    q = mean.copy()
    q[:supported] = direct[:supported]
    a = supported
    if method == "taper":
        w = np.arange(1, 4)[:, None] / 4
        q[a - 3 : a] = (1 - w) * q[a - 3 : a] + w * mean[a - 3 : a]
    elif method == "continue":
        difference = q[a - 1] - mean[a - 1]
        q[a:] = np.maximum(0, q[a:] + difference * np.exp(-DAYS[: 14 - a, None] / 3))
    else:
        assert method == "switch"
    return q


def halo(x, fit):
    h, now = prepare(x)
    assert all(len(v["fitted_weights"]) <= 5 for v in fit["routes"].values())
    # Positions 0..2 cannot reach output 8 in a kernel of at most five taps.
    # The earlier transfer routine checks its entire ledger for finite values.
    h[-7:-4, 5:7] = 0
    return h, now


def sample(x, p, f, fit, delay_fit, river):
    q = p["KWK20"]
    r = {
        k: q[k]
        for k in (
            "hold",
            "day",
            "draw7",
            "map_direct",
            "map_offset",
            "balance_advance",
            "risk_blend",
        )
    }
    last = q["hold"][0]
    outlet = q["map_direct"]
    fill = missing(x, outlet)
    for armed in ("draw7", "map_offset"):
        for name, alt in (("hold", q["hold"]), ("direct", outlet), ("offset", fill)):
            r[armed + "_" + name] = np.where(np.isfinite(q[armed]), q[armed], alt)
    active = r["draw7_offset"]
    for name, other in (
        ("early", q["balance_advance"]),
        ("same", q["balance_residual"]),
    ):
        r[name + "_equal"] = 0.5 * (other + active)
        # Reliance on the inverse-flow estimate rises over one week.
        c = 1 - np.exp(-DAYS / 7)
        r[name + "_lead"] = c * other + (1 - c) * active
        agree = (other - last) * (active - last) > 0
        r[name + "_agree"] = np.where(agree, 0.5 * (active + other), last)
    inbound = f["hefs"].mean(-1)
    h0, now0 = prepare(x)
    h, now = halo(x, river)
    sites = {
        name: np.stack([p[k][name] for k in ("BND20", "COL20", "WLK20")], axis=1)
        for name in ("mean", "det", "day", "hold")
    }

    def path(q0):
        return route(q0, h, now, river)

    def add(name, q0):
        paths = path(q0)
        sites[name] = paths
        # Preserve lead-one station support even when a lower gauge is absent.
        sites[name][:, 0] = q0

    for name, w in delay_fit["lags"].items():
        local, res, advanced = inferred(inbound, w)
        r[name + "_inverse"] = advanced
        r[name + "_raw"] = res
        bend = local + last + delay(active - last, w[0])
        add(name + "_travel", bend)
    base = inbound[:, 2:7].sum(1) + last + delay(q["draw7"] - last, WAVE)
    sites["strict"] = route(base, h0, now0, river)
    sites["halo"] = path(base)
    for name in ("hold", "mean"):
        sites["fallback_" + name] = np.where(
            np.isfinite(sites["halo"]), sites["halo"], sites[name]
        )
    for name in ("mean", "switch", "taper", "continue"):
        wave = source(f, name)
        z = wave[:, 0, None]
        level = limits(x, z, fit)["wet"]
        k = response(x, z, level, fit, "draw7")[:, 0]
        out = response(x, z, level, fit, "draw7", "KES23")[:, 0]
        rate = np.where(np.isfinite(k), k, missing(x, out))
        r["short_" + name] = rate
        add("short_" + name, wave[:, 2:7].sum(1) + last + delay(rate - last, WAVE))
    assert np.allclose(r["short_mean"], active, equal_nan=True)
    return r, sites
