"""Matched historical predictions and sensitivities to a single missed sample."""

import numpy as np
from mt_compare import equal
from mt_data import prepare
from mt_predict import week

from tg_data import SITES, archive, read
from tg_gap import bounds

KEYS = (
    "blend",
    "last_week",
    "median",
    "aligned",
    "half_blend",
    "half_median",
    "half_aligned",
    "gate",
    "reverse",
)
SETTINGS = {
    "complete": (0.0, 0.0),
    "target": (0.0, 0.1),
    "strict": (0.05, 0.05),
    "both": (0.1, 0.1),
}


def narrow(b, n, eps):
    if eps == 0:
        return n == 24
    return (b[..., 1] - b[..., 0]) <= eps + 1e-10


def predictions(x, h, previous):
    # The daily maximum constraints apply to the previous seven days only.
    d = x["hourly"][:, :, -7:]
    n = np.isfinite(d).sum(-1)
    means = np.nansum(d, -1) / np.maximum(n, 1)
    ready = np.isfinite(previous).all(-1) & h["ready"]
    excess = np.where(ready[..., None], previous - means, np.nan)
    median = np.median(excess, axis=-1, keepdims=True)
    aligned = excess.mean(-1, keepdims=True)
    base = h["t_branch_blend"]
    blend = h["hour_cycle_branch_blend"].max(-1)
    prior = previous.mean(-1, keepdims=True)
    forecast = {
        "blend": blend,
        "last_week": np.broadcast_to(prior, base.shape),
        "median": base + median,
        "aligned": base + aligned,
    }
    for k in ("blend", "median", "aligned"):
        forecast["half_" + k] = 0.5 * (forecast[k] + prior)
    # A response is less convincing when it is small against local daily noise.
    noise = 0.1 + np.median(abs(np.diff(previous, axis=-1)), axis=-1, keepdims=True)
    signal = base + median - prior
    trend = previous[..., -3:].mean(-1, keepdims=True) - previous[..., :3].mean(
        -1, keepdims=True
    )
    w = np.square(signal) / (np.square(signal) + np.square(noise))
    forecast["gate"] = prior + w * signal
    forecast["reverse"] = prior + np.where(signal * trend < 0, 0.5, 1.0) * signal
    assert set(forecast) == set(KEYS)
    return {k: week(np.where(ready[..., None], v, np.nan)) for k, v in forecast.items()}


def block(y):
    t, d, _ = archive(y)
    x, z, h = prepare(y)
    i = np.searchsorted(t, x["time"])
    j = i[:, None] + np.arange(-6, 1)
    k = i[:, None] + np.arange(1, 15)
    np.testing.assert_array_equal(t[i], x["time"])
    assert np.all(t[j] <= x["time"][:, None])
    assert np.all(t[k] > x["time"][:, None])
    np.testing.assert_array_equal(d[j].transpose(0, 2, 1, 3), x["hourly"][:, :, -7:])
    np.testing.assert_array_equal(d[k].transpose(0, 2, 1, 3), z["hourly"])
    choice = read("gap-choice")["bracket"]
    model = read("fits")
    pairs, n = bounds(d, model, choice)
    result = {}
    for setting, (ha, ta) in SETTINGS.items():
        valid = narrow(pairs, n, ha)
        earlier = np.where(valid, pairs.mean(-1), np.nan)
        history = earlier[j].transpose(0, 2, 1)
        pred = predictions(x, h, history)
        good = narrow(pairs, n, ta)
        later = np.where(good[..., None], pairs, np.nan)
        future = later[k].transpose(0, 2, 1, 3)
        target = np.stack([week(future[..., a]) for a in range(2)], -1)
        valid_hist = np.isfinite(history).all(-1) & h["ready"]
        complete_hist = (n[j] == 24).all(1)
        ready = np.isfinite(np.stack(list(pred.values()))).all(0)
        ok = np.isfinite(target).all(-1) & ready
        strict_target = (
            (np.lib.stride_tricks.sliding_window_view(n[k] == 24, 7, axis=1))
            .all(-1)
            .transpose(0, 2, 1)
        )
        missing = ~np.isfinite(d[i, :, -1])
        eligible = ok & (complete_hist[..., None] & strict_target)
        assert np.all(ok >= eligible)
        result[setting] = {
            "valid": ok,
            "pred": pred,
            "target": target,
            "eligible": eligible,
            "days": x["time"][:, None] + 86400 * np.arange(7, 15),
            "ready": valid_hist,
            "missing": missing,
            "complete_hist": complete_hist,
            "strict_target": strict_target,
        }
    # This test keeps the previous daily means unchanged. Only the new swing
    # is varied, so none of the previous forecasts is claimed to have run late.
    late = d[i].copy()
    late[:, :, -1] = np.nan
    masked, n2 = bounds(late, model, choice)
    original = np.where(narrow(pairs, n, 0.1), pairs.mean(-1), np.nan)[j].transpose(
        0, 2, 1
    )
    delayed = original.copy()
    delayed[..., -1] = np.where(narrow(masked, n2, 0.1), masked.mean(-1), np.nan)
    altered = {**x, "hourly": x["hourly"].copy()}
    altered["hourly"][:, :, -1, -1] = np.nan
    test = predictions(altered, h, delayed)
    old = result["both"]["pred"]["median"]
    change = test["median"][..., 0] - old[..., 0]
    overlap = np.isfinite(change)
    stats = {
        "ready": np.isfinite(old[..., 0]).sum(),
        "masked": np.isfinite(test["median"][..., 0]).sum(),
        "overlap": overlap.sum(),
        "initially_missing": (overlap & result["both"]["missing"]).sum(),
        "absolute": np.mean(abs(change[overlap])) if overlap.any() else None,
        "maximum": np.max(abs(change[overlap])) if overlap.any() else None,
    }
    return result, stats


def span(e, ok):
    vals = np.where(ok, e, np.nan)
    finite = np.isfinite(vals)
    n = finite.sum((0, 2))
    means = np.nansum(vals, (0, 2)) / np.maximum(n, 1)
    return means[n > 0].mean() if np.any(n) else None


def compare(t, v, b, ok):
    a = t[..., 0]
    z = t[..., 1]
    lo = np.minimum((v - a) ** 2, (v - z) ** 2)
    lo = np.where((v >= a) & (v <= z), 0.0, lo)
    hi = np.maximum((v - a) ** 2, (v - z) ** 2)
    d1 = (v - b) * (v + b - 2 * a)
    d2 = (v - b) * (v + b - 2 * z)

    def root(e):
        val = span(e, ok)
        return np.sqrt(val) if val is not None else None

    return {
        "min": root(lo),
        "max": root(hi),
        "delta_low": span(np.minimum(d1, d2), ok),
        "delta_high": span(np.maximum(d1, d2), ok),
    }


def score(b):
    ok = b["valid"]
    t = b["target"]
    p = b["pred"]
    out = {}
    for k, v in p.items():
        est = np.where(ok, v - t.mean(-1), np.nan)
        out[k] = {
            "equal": equal(est),
            "day14": equal(est[..., -1:]),
            "spring": equal(est[:22]),
            "july": equal(est[22:]),
            "gap": equal(np.where(~b["eligible"], est, np.nan)),
            "sites": {s: equal(est[:, i : i + 1]) for i, s in enumerate(SITES)},
            "blend": compare(t, v, p["blend"], ok),
            "last_week": compare(t, v, p["last_week"], ok),
        }
    return out
