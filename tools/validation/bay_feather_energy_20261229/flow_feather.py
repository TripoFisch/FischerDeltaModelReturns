"""Issue-only hypotheses for temperature trajectories and thermal pulses."""

from functools import lru_cache

import numpy as np

from feather_data import SITES
from feather_inputs import DAY, read
from fit_feather import COEFFICIENTS, STEPS, TAU, calendar, filtered

AREA = 4300 * 4046.8564224
CAPACITY = 57000 * 1233.48183754752
CP = 4.186e6
CFS = 0.028316846592
CARRY = tuple(k + str(i) for k in COEFFICIENTS for i in range(4))
ANCHOR = ("persistent", "decay1", "decay3", "decay7", "decay14", "adaptive")
STORAGE = (
    "fixed_time",
    "shallow",
    "half",
    "full",
    "slack",
    "extra",
    "cooling",
    "exchange",
    "partial",
)
PROFILE = ("flat", "harmonic", "yesterday", "three", "weather", "fitted")
ARRIVAL = ("local", "instant", "constant", "regime", "partial", "scaled")


@lru_cache
def coefficients(case):
    return read("fits")["civil" if case == "civil" else "main"]


def avg(v, axis):
    n = np.isfinite(v).sum(axis)
    return np.nansum(v, axis=axis) / np.maximum(1, n)


def blocks(x, fit):
    t = x["start"][:, None] + np.arange(15) * DAY
    prior = x["start"][:, None] + np.arange(-13, 1) * DAY
    mean = calendar(t) @ fit["normal"]
    state = calendar(prior) @ fit["normal"]
    met = x["met"].mean(-1) - mean[:, :, 4]
    return mean[:, :, :4], state[:, :, :4], met


def prepare(x, fields):
    for key, v in fields.items():
        fields[key] = np.where(x["ready"][:, None, :], np.clip(v, 0.5, 35), np.nan)
        assert np.array_equal(np.isfinite(fields[key]).all(1), x["ready"]), key
    return fields


def start(x):
    return x["days"][:, -1, :4][:, None, :]


def air_paths(x, fit):
    mean, _, met = blocks(x, fit)
    origin = start(x)
    ref = mean[:, 1:]
    change = ref - mean[:, :1]
    last = np.broadcast_to(origin, ref.shape)
    recent = x["days"][:, -4:, :4]
    rate = (recent[:, -1] - recent[:, 0]) / 3
    trend = np.where(np.isfinite(rate), rate, 0)[:, None, :]
    terms = {
        "hold": np.broadcast_to(x["latest"][:, None, :4], ref.shape),
        "mean": last,
        "season": ref + (origin - mean[:, :1]) * np.exp(-STEPS[None, :, None] / 7),
        "trend": last + trend * np.minimum(2, STEPS)[None, :, None],
    }
    for name in CARRY:
        w = np.array([row["step"] for row in fit["responses"][name]])
        z = filtered(met, TAU[int(name[-1])])
        terms[name] = (
            last + (z[:, 1:] - z[:, :1])[:, :, None] * w[:, 0] + change * w[:, 1]
        )
    return prepare(x, terms)


def anchored(x, fit, method):
    mean, ref, met = blocks(x, fit)
    origin = start(x)
    beta = np.array([row["step"][0] for row in fit["responses"][method]])
    air = filtered(met, TAU[int(method[-1])])
    basis = mean + air[:, :, None] * beta
    differ = origin - basis[:, :1]
    days = STEPS[None, :, None]
    recent = x["days"][:, :, :4]
    departure = avg(recent - ref, 1)
    variance = 14 * avg(np.diff(recent, axis=1) ** 2, 1)
    rate = variance / (variance + departure**2 + 1e-9)
    rate[np.isfinite(recent).sum(1) < 10] = 0
    profiles = {
        "persistent": basis[:, 1:] + differ,
        "adaptive": basis[:, 1:] + differ * np.exp(-days * rate[:, None, :] / 7),
    }
    for tau in (1, 3, 7, 14):
        profiles["decay" + str(tau)] = basis[:, 1:] + differ * np.exp(-days / tau)
    return prepare(x, profiles)


def storage_state(x, fraction=0.5, low_cfs=600, exchange=20):
    total = x["days"][:, -1, 4]
    low = np.minimum(total, CFS * low_cfs)
    bay = total - low
    valid = np.isfinite(total) & (total > 0)
    assert np.allclose((low + bay)[valid], total[valid]) and np.all(bay[valid] >= 0)
    share = np.where(valid, bay / np.maximum(1e-6, total), 0.0)
    # A deliberately simplified perturbation budget. The unknown pumped
    # exchange and irrigation partition remain sources of uncertainty.
    water = CP * np.where(valid, bay, 0.0)
    heat = AREA * exchange
    gain = heat / (water + heat)
    time = CP * CAPACITY * fraction / (water + heat) / DAY
    return valid, share, gain, time


def propagate(x, fit, model, delta):
    # New heating at the outlet can be attenuated at the lower reaches.
    q = x["days"][:, -1, 4]
    out = model.copy()
    for j, area in enumerate((0.0, 0.35e6, 0.74e6)):
        damp = np.exp(-20 * area / (CP * np.maximum(1, q)))
        out[:, :, j] += np.where(np.isfinite(damp), damp, 0.0)[:, None] * delta
    return out


def reservoir(x, fit, ref):
    params = {
        "shallow": (0.25, 600, 20),
        "half": (0.5, 600, 20),
        "full": (1.0, 600, 20),
        "slack": (0.5, 300, 20),
        "extra": (0.5, 1200, 20),
        "cooling": (0.5, 600, 10),
        "exchange": (0.5, 600, 40),
        "partial": (0.5, 600, 20),
        "fixed_time": (0.5, 600, 20),
    }
    values = {}
    mean, _, air = blocks(x, fit)
    level = mean[:, 1:, 0] - mean[:, :1, 0]
    recent = start(x)
    low = ref[:, :, 3] - recent[:, :, 3]
    current = ref[:, :, 0] - recent[:, :, 0]
    for name, args in params.items():
        valid, share, gain, time = storage_state(x, *args)
        if name == "fixed_time":
            time = np.full_like(time, 3.0)
        v = filtered(air, time)
        pond = gain[:, None] * (v[:, 1:] - v[:, :1]) + level
        revised = (1 - share[:, None]) * low + share[:, None] * pond
        correction = revised - current
        if name == "partial":
            correction *= 0.5
        delta = np.where(valid[:, None] & np.isfinite(correction), correction, 0.0)
        values[name] = propagate(x, fit, ref, delta)
    return prepare(x, values)


def cycles(x, fit):
    series = x["hours"][:, -7:, :4].transpose(0, 2, 1, 3)
    anomaly = series - avg(series, -1)[..., None]
    v = anomaly.reshape(-1, 7 * 24)
    phase = np.arange(24) * 2 * np.pi / 24
    b = np.stack(
        [np.sin(phase), np.cos(phase), np.sin(2 * phase), np.cos(2 * phase)], axis=1
    )
    z = np.tile(b, (7, 1))
    result = np.zeros((len(v), 24))
    for i, item in enumerate(v):
        ok = np.isfinite(item)
        if ok.sum() >= 72:
            result[i] = b @ np.linalg.lstsq(z[ok], item[ok], rcond=None)[0]
    base = result.reshape(len(series), 4, 24)[:, None]
    latest = anomaly[:, :, -1][:, None]
    recent = avg(anomaly[:, :, -3:], 2)[:, None]
    wind = np.ptp(x["met"], axis=-1)
    adjust = np.sqrt(np.maximum(3, wind[:, 1:]) / np.maximum(3, wind[:, :1])).clip(
        0.65, 1.4
    )
    u = np.array(fit["amplitude"])
    q = x["days"][:, -1, 4]
    ratio = np.sqrt(fit["average_q"] / np.maximum(q, 1))
    features = np.stack(
        [
            np.ones_like(wind[:, 1:]),
            wind[:, 1:],
            np.broadcast_to(ratio[:, None], wind[:, 1:].shape),
        ],
        axis=-1,
    )
    target = features @ u.T
    multiplier = target / np.maximum(0.2, np.ptp(base, axis=-1))
    multiplier = np.where(np.isfinite(multiplier), np.clip(multiplier, 0.5, 1.8), 1.0)
    patterns = {
        "flat": np.zeros_like(base),
        "harmonic": base,
        "yesterday": latest,
        "three": recent,
        "weather": base * adjust[:, :, None, None],
        "fitted": base * multiplier[..., None],
    }
    out = {}
    for key, d in patterns.items():
        wave = np.where(np.isfinite(d), d, base)
        out[key] = wave - wave.mean(-1, keepdims=True)
    return out


def assert_mean(z, ref):
    np.testing.assert_allclose(z.mean(-1), ref, atol=1e-9, rtol=0, equal_nan=True)


def arrival(x, fit, daily, form):
    rates = x["days"][:, -1, 4]
    output = {}
    for name in ARRIVAL:
        out = daily[..., None] + np.broadcast_to(form, daily.shape + (24,))
        if name != "local":
            for s, j in ((0, 1), (1, 2)):
                entry = fit["lag"][SITES[s]]
                low, high = entry["low"]["lag"], entry["high"]["lag"]
                lags = np.where(rates <= fit["lag"]["median"], low, high)
                if name == "instant":
                    lags[:] = 0
                if name == "constant":
                    lags[:] = entry["all"]["lag"]
                for n, lag in enumerate(lags):
                    path = out[n, :, s].reshape(-1)
                    previous = x["hours"][n, -1, s]
                    left = 24 - int(lag)
                    transit = np.r_[previous, path][left : left + len(path)].reshape(
                        14, 24
                    )
                    term = transit - avg(transit, -1)[:, None]
                    origin = out[n, :, j] - daily[n, :, j, None]
                    if name == "scaled":
                        ratio = np.ptp(origin, axis=1) / np.maximum(
                            0.2, np.ptp(term, axis=1)
                        )
                        term = term * np.clip(ratio, 0.5, 2.0)[:, None]
                    blend = 0.5 if name == "partial" else 1.0
                    v = np.where(
                        np.isfinite(term), blend * term + (1 - blend) * origin, origin
                    )
                    out[n, :, j] = daily[n, :, j, None] + v - v.mean(-1, keepdims=True)
        assert_mean(out, daily)
        output[name] = out
    return output


def predict(x, mode, picks):
    fit = coefficients(mode)
    t = air_paths(x, fit)
    t.update(anchored(x, fit, picks["carry"]))
    t.update(reservoir(x, fit, t[picks["anchor"]]))
    chosen = t[picks["daily"]]
    shape = cycles(x, fit)
    profiles = {k: chosen[..., None] + w for k, w in shape.items()}
    for v in profiles.values():
        assert_mean(v, chosen)
    patterns = arrival(x, fit, chosen, shape[picks["profile"]])
    return t, {**profiles, **patterns}
