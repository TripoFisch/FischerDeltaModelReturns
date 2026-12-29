"""Translate the departure between a prior daily mean and future arrivals."""

import numpy as np
from rr_energy import AREA

T = np.arange(-23, 337)
ZERO = 119


def launch(x):
    # 120 historical hours end at index 119. At an embargoed launch
    # the missing last slot is a forecast from the previous cycle too.
    prior = x["history"].copy()
    late = x["later"]
    prior[late, -1] = prior[late, -25]
    phase = prior[:, -24:]
    cycle = phase - phase.mean(1, keepdims=True) + x["initial"][:, None]
    predicted = np.tile(cycle, (1, 14))
    origin = np.concatenate([prior, predicted], axis=1)
    move = np.concatenate(
        [np.zeros_like(prior), np.repeat(x["change"], 24, axis=1)], axis=1
    )
    return origin, move


def shift(a, lag):
    offset = T[None, :] + ZERO - lag[:, None]
    index = np.floor(offset).astype(int)
    assert index.min() >= 0 and index.max() < a.shape[1]
    fraction = offset - index
    assert (fraction >= 0).all() and (fraction < 1).all()
    left = np.take_along_axis(a, index, axis=1)
    right = np.take_along_axis(a, np.minimum(a.shape[1] - 1, index + 1), axis=1)
    aligned = np.where(fraction == 0, left, left * (1 - fraction) + right * fraction)
    days = aligned.reshape(len(lag), 15, 24).mean(-1)
    return days[:, 1:] - days[:, :1]


def model(x, setting):
    source, step = launch(x)
    q = x["flow"]
    n = len(q)
    rate = np.where(x["admit"], q, 1.0)
    base = setting["volume"] / rate / 3600
    delays = {
        "volume": base,
        "shallow": 0.6 * AREA / rate / 3600,
        "fixed": np.full(n, setting["hours"], float),
        "square_root": setting["hours"] * np.sqrt(setting["flow"] / rate),
        "earlier_day": base + 24,
        "short": base * 0.5,
        "long": base * 1.5,
    }
    out = x["base"].copy()
    records = {}
    pairs = {}
    for k, delay in delays.items():
        ok = x["admit"] & (delay > 0) & (delay <= 72.0)
        times = np.where(ok, delay, 0.0)
        observed = shift(source, times)
        planned = shift(step, times)
        assert abs(shift(np.full_like(source, 11.0), times)).max() < 1e-10
        allowed = ok & np.isfinite(observed + planned).all(1)
        if k == "volume":
            records["primary"] = allowed

        def change(v, eligible=allowed):
            return np.where(eligible[:, None], v, 0.0)

        a = change(observed)
        b = change(planned - x["change"])
        pairs[k] = (allowed, a, b)
        out[k] = out["now"] + x["attenuation"][:, None] * (a + b)
        records[k] = {
            "valid": allowed.sum(),
            "lag_h": np.quantile(times[allowed], [0, 0.1, 0.5, 0.9, 1])
            if allowed.any()
            else None,
        }
    return finish(out, records, pairs, x)


def finish(out, records, pairs, x):
    keep = x["attenuation"][:, None]
    _, a, b = pairs["volume"]
    out["incoming"] = out["now"] + keep * a
    out["calendar"] = out["now"] + keep * b
    out["reverse"] = out["now"] - keep * (a + b)
    valid = pairs["short"][0] & pairs["long"][0]
    mix = np.where(valid[:, None], (out["short"] + out["long"]) / 2, out["now"])
    out["mixture"] = mix
    records["mixture"] = {"valid": valid.sum()}
    for k, v in out.items():
        np.testing.assert_array_equal(np.isfinite(v), np.isfinite(out["now"]))
        if k not in x["base"]:
            np.testing.assert_allclose(
                v[~x["admit"]], out["now"][~x["admit"]], atol=0, rtol=0
            )
    records["changed"] = {
        k: (abs(v - out["now"]) > 1e-10).sum() for k, v in out.items()
    }
    return out, records
