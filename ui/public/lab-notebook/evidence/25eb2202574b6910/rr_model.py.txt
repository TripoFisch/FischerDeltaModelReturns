"""Learn on the earlier year only. Every proposal is a change at issue."""

import numpy as np
from scipy.optimize import lsq_linear

from rr_energy import features, source_curve


def train(x, z):
    params = {"curve": source_curve(x)}
    _raw, groups, mask = features(x, params["curve"])
    diff = z["daily"] - x["history"][:, -1, 0:1]
    usable = np.isfinite(diff) & mask[:, None] & x["valid"][:, None]
    assert usable.sum() >= 700
    y = diff[usable]
    for k, v in groups.items():
        # Nonnegative response in each direction. Keep all heat multipliers
        # within two and the direct air, source and lag effects within one.
        X = v[usable]
        p = X.shape[1]
        limit = np.ones(p)
        if k in ("energy_fit", "all_inputs"):
            limit[-3:] = 2.0
        ridge = np.sqrt(0.05 * len(y)) * np.eye(p)
        fit = lsq_linear(
            np.vstack([X, ridge]), np.concatenate([y, np.zeros(p)]), bounds=(0, limit)
        )
        assert fit.success
        params[k] = fit.x
    return params


def expect(x, params):
    raw, groups, mask = features(x, params["curve"])
    for k, v in groups.items():
        raw[k] = v @ np.asarray(params[k])
    level = x["history"][:, -1, :1]
    change = {k: np.where(mask[:, None], d, 0.0) for k, d in raw.items()}
    pred = {
        "mean": np.broadcast_to(level, (len(level), 14)),
        "hold": np.broadcast_to(x["last"][:, None], (len(level), 14)),
    }
    pred.update({k: level + d for k, d in change.items()})
    forecasts = {k: np.where(x["valid"][:, None], v, np.nan) for k, v in pred.items()}
    for v in forecasts.values():
        assert np.isfinite(v).all(-1).tolist() == x["valid"].tolist()
        assert (v[x["valid"]] >= 0.5).all() and (v[x["valid"]] <= 35.0).all()
    return forecasts, {"valid": x["valid"].sum(), "usable": (mask & x["valid"]).sum()}


def cycles(x):
    block = x["cycle"][:, -7:]
    n = np.isfinite(block).all(-1)
    p = np.where(n[..., None], block, 0.0)
    dev = p - p.mean(-1, keepdims=True)
    recent = dev.sum(1) / np.maximum(n.sum(1)[:, None], 1)
    held = dev[:, -1]
    # No imputed last day shape. A partial day has zero amplitude.
    spread = np.ptp(x["air"], axis=2)
    ratio = np.clip((spread[:, 1:] + 2) / (spread[:, :1] + 2), 0.5, 2.0)
    flat = np.zeros_like(ratio[..., None] * held[:, None])
    return {
        "previous": flat + held[:, None],
        "flat": flat,
        "average": flat + recent[:, None],
        "range": recent[:, None] * ratio[..., None],
    }


def hours(x, pred, comparison="previous"):
    profile = cycles(x)[comparison]
    out = {
        k: v[..., None] + (profile if k != "hold" else profile * 0)
        for k, v in pred.items()
    }
    for k, v in out.items():
        np.testing.assert_allclose(v.mean(-1), pred[k], atol=1e-11, rtol=0)
    return out
