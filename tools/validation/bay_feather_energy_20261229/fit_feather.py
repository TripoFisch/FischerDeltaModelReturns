"""Thermal memory, seasonal reference, travel and profile fits through 2022."""

from datetime import UTC, datetime

import numpy as np
from forcing_source import training
from scipy.optimize import least_squares

from feather_data import SITES, average, panel
from feather_inputs import DAY, save

TAU = (0.25, 1.0, 3.0, 7.0)
STEPS = np.arange(1, 15)
COEFFICIENTS = {"adjacent": (1,), "spread": (1, 3, 7, 14)}
ORIGIN = datetime(2000, 1, 1, tzinfo=UTC).timestamp()


def calendar(t):
    phase = 2 * np.pi * (t - DAY / 2 - ORIGIN) / (365.2425 * DAY)
    return np.stack([np.ones_like(phase), np.cos(phase), np.sin(phase)], axis=-1)


def regress(z, v, width=0.3):
    ok = np.isfinite(v) & np.isfinite(z).all(-1)
    x = z[ok]
    y = v[ok]
    assert len(y) > 80
    p = np.linalg.lstsq(x, y, rcond=None)[0]
    model = least_squares(lambda b: x @ b - y, p, loss="soft_l1", f_scale=width)
    assert model.success
    return model.x


def filtered(signal, tau):
    """Retain the initial level while adjusting to projected changes."""
    a = np.exp(-1 / tau)
    v = signal.copy()
    for i in range(1, signal.shape[1]):
        v[:, i] = v[:, i - 1] * a + signal[:, i] * (1 - a)
    return v


def response(t, v, air, tau, lags, normal):
    pattern = calendar(t) @ normal
    shape = np.lib.stride_tricks.sliding_window_view
    w = shape(v[:, :, :4], 15, axis=1)
    u = shape(air.mean(-1) - pattern[:, :, 4], 15, axis=1)
    level = shape(pattern[:, :, :4], 15, axis=1)
    a = filtered(u.reshape(-1, 15), tau)
    target = (w[..., lags] - w[..., :1]).transpose(0, 1, 3, 2).reshape(-1, 4)
    temp = (level[..., lags] - level[..., :1]).transpose(0, 1, 3, 2).reshape(-1, 4)
    delta = (a[:, lags] - a[:, :1]).ravel()
    rows = []
    for j in range(4):
        x = np.stack([delta, temp[:, j]], axis=1)
        ok = np.isfinite(x).all(-1) & np.isfinite(target[:, j])
        assert ok.sum() > 125
        model = least_squares(
            lambda b, x=x, ok=ok, j=j: x[ok] @ b - target[ok, j],
            [0.1, 1.0],
            bounds=(0, [1.0, 1.25]),
            loss="soft_l1",
            f_scale=0.35,
        )
        assert model.success
        rows.append({"step": model.x.tolist(), "n": int(ok.sum())})
    return rows


def lag_profiles(hour, flow):
    # Daily differencing helps remove the shared day/night periodicity.
    flat = hour.transpose(0, 1, 3, 2).reshape(len(hour), -1, 4)
    d = flat[:, 24:] - flat[:, :-24]
    q = np.repeat(flow, 24, axis=1)[:, 24:]
    cut = np.nanmedian(q)

    def pair(x, y):
        valid = np.isfinite(x) & np.isfinite(y)
        n = int(valid.sum())
        assert n >= 60
        return {"n": n, "r": float(np.corrcoef(x[valid], y[valid])[0, 1])}

    out = {"median": float(cut)}
    for j in (0, 1):
        link = {}
        for key, take in (
            ("all", np.isfinite(q)),
            ("low", q <= cut),
            ("high", q > cut),
        ):
            predictions = []
            for lag in range(25):
                k = np.s_[lag:]
                m = np.s_[:-lag] if lag else np.s_[:]
                first = np.where(take[:, m], d[:, m, j], np.nan)
                second = d[:, k, j + 1]
                predictions.append(pair(first, second))
            best = max(range(1, 25), key=lambda i: predictions[i]["r"])
            link[key] = {"lag": best, "curve": predictions}
        out[SITES[j]] = link
    return out


def fit(mode):
    year = (2021, 2022)
    t, _, m = training(mode)
    cols = []
    for j, y in enumerate(year):
        dates, w, _, _, _ = panel(y, mode == "civil")
        assert np.array_equal(dates, t[j, : len(dates)])
        cols.append(w)
    t = t[:, : len(dates)]
    air = m[:, : len(dates)]
    hour = np.stack(cols)
    v = average(hour)
    normal = np.column_stack(
        [
            regress(calendar(t), w)
            for w in (*[v[:, :, i] for i in range(4)], air.mean(-1))
        ]
    )
    memory = {}
    for i, tau in enumerate(TAU):
        for name, steps in COEFFICIENTS.items():
            memory[f"{name}{i}"] = response(t, v, air, tau, steps, normal)
    lag = lag_profiles(hour[:, :, :4], v[:, :, 4])
    by_year = {
        str(y): lag_profiles(hour[i : i + 1, :, :4], v[i : i + 1, :, 4])
        for i, y in enumerate(year)
    }
    q0 = np.nanmedian(v[:, :, 4])
    qshape = np.sqrt(q0 / np.maximum(1, v[:, :, 4]))
    amp = []
    for j in range(4):
        x = np.stack(
            [
                np.ones_like(qshape),
                np.ptp(air, axis=2),
                qshape if j < 3 else np.zeros_like(qshape),
            ],
            axis=2,
        )
        y = np.ptp(hour[:, :, j], axis=2)
        b = regress(x, y, width=0.4)
        amp.append(b.tolist())
    return {
        "normal": normal.tolist(),
        "responses": memory,
        "lag": lag,
        "by_year": by_year,
        "amplitude": amp,
        "average_q": q0,
        "grl_quartile": np.nanquantile(v[:, :, 5], 0.25),
    }


if __name__ == "__main__":
    profiles = {mode: fit(mode) for mode in ("main", "civil")}
    save("fits", profiles)
    q = profiles["main"]
    print(q["average_q"], q["grl_quartile"], q["responses"]["spread1"])
    for key in ("FTA", "FOW"):
        print(
            key,
            {
                k: (v["lag"], round(v["curve"][v["lag"]]["r"], 3))
                for k, v in q["lag"][key].items()
            },
        )
