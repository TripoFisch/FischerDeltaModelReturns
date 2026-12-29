"""Separate antecedents, issue clocks, and observations used only by the evaluator."""

from datetime import UTC, datetime
from functools import lru_cache

import numpy as np
from forcing_source import NAMES, issued, training
from scipy.optimize import lsq_linear
from source_hours import DAY, H, clock, stamp

from collect_spawn import load
from spawn_inputs import THERMAL, read, save

SITES = [*NAMES[:8], "FRA25"]
FLOWS = NAMES[8:]
SAC = (0, 1, 2, 3, 4)
FEA = (5, 6, 7)
RIF = (8,)
GROUPS = {"sacramento": SAC, "feather": FEA, "riffle": RIF}
CAMPAIGN = ("spring", "july")
YEARS = (2023, 2024, 2026)
CASES = ("main", "warm", "cold", "embargo", "civil")
LEAD = np.arange(1, 15)
ALL = (*NAMES, "FRA25", "SHA15", "ORO15")
TIDX = (*range(8), 12)
FIDX = (8, 9, 10, 11)
NOMINAL = (22, 17)


def times(y):
    assert y in YEARS
    return np.concatenate(
        [
            stamp(str(y) + "-" + start) + np.arange(n) * DAY
            for start, n in zip(("05-26", "07-01"), NOMINAL, strict=True)
        ]
    )


def average(a):
    n = np.sum(np.isfinite(a), axis=-1)
    return np.where(n >= 18, np.nansum(a, axis=-1) / np.maximum(n, 1), np.nan)


def records(y, variant="main"):
    # The original archive and new thermometer retain their separate raw stamps.
    civil = variant == "civil"
    extra = load(y, "H", "civil" if civil else "main")
    with np.load(THERMAL / f"water-{y}.npz", allow_pickle=False) as raw:
        t = clock(y)
        assert np.array_equal(raw["hours"], t)
        first = t[0]
        n = (stamp(str(y) + "-07-31") - first) // H + 1
        assert n == 80 * 24
        s = slice(int(civil), n + int(civil))
        obs = np.stack(
            [raw[k][s] if k != "FRA25" else extra[0][:n] for k in ALL], axis=1
        )
        flag = np.stack(
            [raw[k + "_flags"][s] != "" if k != "FRA25" else extra[1][:n] for k in ALL],
            axis=1,
        )
    d = obs.reshape(-1, 24, len(ALL)).transpose(0, 2, 1)
    q = flag.reshape(-1, 24, len(ALL)).transpose(0, 2, 1)
    return t[23:n:24], d, q


@lru_cache
def weather(y):
    t = times(y)
    i = NOMINAL[0]
    return np.concatenate(
        [issued(y, "spring", t[:i]), issued(y, "summer", t[i:])], axis=0
    )


@lru_cache
def local_weather():
    return read("local-air")


def sample(y, variant="main", local=False, truncate=None):
    assert variant in CASES
    t = times(y)
    dates, values, flags = records(y, variant)
    met = weather(y)
    if truncate is not None:
        # Deliberately damage every observation after the issue. The forecast
        # should still agree with the corresponding row from the full run.
        t = t[:truncate]
        met = met[:truncate]
        values[dates > t[-1]] = np.nan
    now = np.searchsorted(dates, t)
    np.testing.assert_array_equal(dates[now], t)
    history = now[:, None] + np.arange(-13, 1)
    future = now[:, None] + LEAD
    assert history.min() == 0 and future.max() < len(values)
    assert np.all(dates[future] > t[:, None])
    h = values[history].transpose(0, 2, 1, 3).copy()
    if variant in ("civil", "embargo"):
        h[:, :, -1, -1] = np.nan
    if variant in ("cold", "warm"):
        sign = 1 if variant == "warm" else -1
        h[:, TIDX] += sign * 0.3
        h[:, FIDX] *= 1 + sign * 0.05
    source = h[:, :, -1]
    raw = np.where(
        np.isfinite(source[:, :, -1]),
        source[:, :, -1],
        np.where(np.isfinite(source[:, :, -2]), source[:, :, -2], source[:, :, -3]),
    )
    days = average(h)
    inputs = {
        "time": t,
        "history": days[:, :12],
        "raw": raw[:, :12],
        "met": met,
        "storage": days[:, 13:, -1],
        "stored": days[:, 13:],
        "riffle": days[:, 12],
        "latest": raw[:, 12],
        "hourly": h[:, TIDX],
    }
    if local:
        idx = local_weather()
        support = []
        cells = []
        for u in t:
            k = datetime.fromtimestamp(int(u), UTC).strftime("%Y%m%d")
            support.append(k in idx)
            if k in idx:
                rec = idx[k]
                assert rec["launch"] == u and rec["issue"] == u - 20 * H
                assert tuple(s + "25" for s in rec["sites"]) == tuple(SITES)
                cells.append(
                    np.array(rec["temperature"]).reshape(15, 3, 9).transpose(2, 0, 1)
                )
            else:
                cells.append(np.full((9, 15, 3), np.nan))
        inputs["regional"] = np.array(cells)
        inputs["spatial"] = np.array(support)
    observed = values[future].transpose(0, 2, 1, 3)
    tag = flags[future].transpose(0, 2, 1, 3)
    valid_start = np.isfinite(days[:, :, -1]) & np.isfinite(raw)
    ok = np.isfinite(observed).all(-1) & ~tag.any(-1)
    targets = {
        "temp": average(observed[:, TIDX]),
        "flow": average(observed[:, FIDX]),
        "hourly": observed[:, TIDX],
        "clean": ok[:, TIDX],
        "clean_flow": ok[:, FIDX],
        "ready": valid_start[:, TIDX],
        "ready_flow": valid_start[:, FIDX],
    }
    return inputs, targets


def curve(t):
    # A quadratic over this limited season. No extrapolation beyond July.
    y = datetime.fromtimestamp(int(t.ravel()[0]), UTC).year
    d = (t - stamp(str(y) + "-06-21")) / (40 * DAY)
    return np.stack([np.ones_like(d), d, d**2], axis=-1)


def fit(variant):
    assert variant in ("main", "civil")
    dates, _, a = training(variant)
    air = a[:, :80].mean(-1)
    allvalues = []
    for row, y in enumerate((2021, 2022)):
        t, h, _ = records(y, variant)
        np.testing.assert_array_equal(t, dates[row, :80])
        allvalues.append(average(h))
    v = np.stack(allvalues)
    b = np.stack([curve(t[:80]) for t in dates])

    def coefficients(z):
        ok = np.isfinite(z)
        return np.linalg.lstsq(b[ok], z[ok], rcond=None)[0]

    at = coefficients(air)
    ft = coefficients(v[:, :, 12])
    ct = coefficients(v[:, :, 5] - v[:, :, 12])
    z = v[:, :, 12] - b @ ft
    r = air - b @ at
    design = np.stack([z[:, :-1], r[:, 1:]], axis=-1)
    valid = np.isfinite(design).all(-1) & np.isfinite(z[:, 1:])
    x = design[valid]
    y = z[:, 1:][valid]
    lag = float(np.clip((y @ x[:, 0]) / (x[:, 0] @ x[:, 0]), 0, 1))
    reg = lsq_linear(x, y, bounds=(0, [1, 0.5]))
    assert reg.success
    q = v[:, 13:, [9, 11]]
    percentiles = np.nanquantile(q, [0.10, 0.25, 0.50], axis=(0, 1))
    return {
        "calendar_water": ft.tolist(),
        "calendar_contrast": ct.tolist(),
        "calendar_air": at.tolist(),
        "lag": lag,
        "daily_response": reg.x.tolist(),
        "n": len(y),
        "quantiles": percentiles.tolist(),
        "n_discharge": np.isfinite(q).sum(axis=(0, 1)).tolist(),
    }


if __name__ == "__main__":
    fits = {variant: fit(variant) for variant in ("main", "civil")}
    save("riffle-fits", fits)
    print(fits["main"])
