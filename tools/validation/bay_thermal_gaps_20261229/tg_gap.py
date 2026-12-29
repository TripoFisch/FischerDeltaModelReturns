"""Reconstruct or bracket single-hour gaps with the same-day observations only."""

from functools import lru_cache

import numpy as np

from tg_data import SITES, archive

METHODS = ("observed", "linear", "quadratic", "harmonic", "prior")
LIMITS = tuple(f"{v}_{k}" for v in ("max", "p99") for k in ("slope", "bend", "both"))


def model():
    _, d, f = archive(2021)
    out = {}
    bad = ~np.isfinite(d)
    pooled = np.nonzero(bad & (bad.sum(-1, keepdims=True) == 1))[2].tolist()
    assert pooled
    for i, s in enumerate(SITES):
        z = d[:, i].copy()
        z[f[:, i]] = np.nan
        complete = z[np.isfinite(z).all(-1)]
        missing = np.nonzero(bad[:, i] & (bad[:, i].sum(-1, keepdims=True) == 1))[
            1
        ].tolist()
        shape = complete - complete.mean(-1, keepdims=True)
        assert len(shape)
        out[s] = {
            "complete": len(shape),
            "profile": shape.mean(0),
            "gaps": missing or pooled,
            "pooled": not missing,
        }
        for k, n in (("slope", 1), ("bend", 2)):
            diff = abs(np.diff(z, n=n, axis=-1))
            values = diff[np.isfinite(diff)]
            out[s][k] = {
                "n": len(values),
                "max": values.max(),
                "p99": np.quantile(values, 0.99, method="higher"),
            }
    return out


@lru_cache
def weights(j):
    hour = np.arange(24)
    ix = hour[hour != j]
    near = ix[np.argsort(abs(ix - j), kind="stable")[:4]]
    quad = np.zeros(24)
    quad[near] = np.linalg.pinv(np.vander(near - j, 3, increasing=True))[0]
    omega = hour * np.pi / 12
    wave = np.stack(
        [
            np.ones(24),
            np.cos(omega),
            np.sin(omega),
            np.cos(2 * omega),
            np.sin(2 * omega),
        ],
        1,
    )
    harmonic = np.zeros(24)
    harmonic[ix] = wave[j] @ np.linalg.pinv(wave[ix])
    return quad, harmonic


def single(data, j, m):
    """Return estimates and intervals of the daily high with column j concealed."""
    z = np.asarray(data, float).copy()
    z[:, j] = np.nan
    assert (np.isfinite(z).sum(-1) == 23).all()
    high = np.nanmax(z, 1)
    observed = np.nanmean(z, 1)
    profile = np.asarray(m["profile"])
    fill = observed + profile[j] * 24 / 23
    ix = [k for k in (j - 1, j + 1) if 0 <= k < 24]
    linear = z[:, ix].mean(-1)
    if len(ix) == 2:
        center, weight = linear, 0.5
    else:
        step = 1 if j == 0 else -1
        center, weight = 2 * z[:, j + step] - z[:, j + 2 * step], 1.0
    quad, harmonic = weights(j)
    zz = np.nan_to_num(z)
    values = {
        "observed": high,
        "linear": np.maximum(high, linear),
        "quadratic": np.maximum(high, zz @ quad),
        "harmonic": np.maximum(high, zz @ harmonic),
        "prior": np.maximum(high, fill),
    }
    candidates = {}
    for kind in ("max", "p99"):
        a = m["slope"][kind]
        b = m["bend"][kind] * weight
        low = z[:, ix].max(-1) - a
        top = z[:, ix].min(-1) + a
        bottom = center - b
        ceiling = center + b
        for key, floor, u in [
            ("slope", low, top),
            ("bend", bottom, ceiling),
            ("both", np.maximum(low, bottom), np.minimum(top, ceiling)),
        ]:
            ok = floor <= u + 1e-10
            candidates[f"{kind}_{key}"] = np.column_stack(
                [
                    np.where(ok, np.maximum(high, floor), np.nan),
                    np.where(ok, np.maximum(high, np.maximum(u, floor)), np.nan),
                ]
            )
    return values, candidates


def bounds(z, m, choice):
    """Return each supported daily lower and upper sampled high, plus count."""
    result = np.full(z.shape[:2] + (2,), np.nan)
    count = np.isfinite(z).sum(-1)
    for i, s in enumerate(SITES):
        valid = count[:, i] == 24
        result[valid, i, :] = z[valid, i].max(-1)[:, None]
        for j in range(24):
            partial = (count[:, i] == 23) & ~np.isfinite(z[:, i, j])
            if np.any(partial):
                result[partial, i, :] = single(z[partial, i], j, m[s])[1][choice]
    return result, count


def errors(e):
    return {
        "n": e.size,
        "bias": e.mean() if e.size else None,
        "mae": np.mean(abs(e)) if e.size else None,
        "max_high": np.max(e) if e.size else None,
        "max_low": np.min(e) if e.size else None,
        "large": (abs(e) > 0.3 + 1e-10).sum(),
    }


def cover(pair, t):
    lo = pair[..., 0]
    hi = pair[..., 1]
    w = hi - lo
    assert np.all(w[np.isfinite(w)] >= -1e-10)
    ok = np.isfinite(w)
    a = ok & (w <= 0.1 + 1e-10)
    hit = ok & (lo <= t + 1e-10) & (hi >= t - 1e-10)
    return {
        "n": t.size,
        "supported": ok.sum(),
        "covered": hit.sum(),
        "narrow": a.sum(),
        "narrow_hit": (a & hit).sum(),
        "width": w[ok].mean() if ok.any() else None,
        "narrow_width": w[a].mean() if a.any() else None,
    }


def tests(data, m):
    z = data[np.isfinite(data).all(-1)]
    clock = np.arange(len(z))
    ref = z.max(-1)
    peak = z.argmax(-1)
    obs = ref[:, None] * np.ones(24)
    output = [single(z, j, m) for j in range(24)]
    values = {k: np.stack([v[k] for v, _ in output], 1) for k in METHODS}
    ranges = {k: np.stack([v[k] for _, v in output], 1) for k in LIMITS}
    scores = {
        k: {
            "all": errors(v - obs),
            "peak": errors(v[clock, peak] - ref),
            "edge": errors((v - obs)[:, [0, 23]]),
        }
        for k, v in values.items()
    }
    intervals = {
        k: {
            "all": cover(v, obs),
            "peak": cover(v[clock, peak], ref),
            "edge": cover(v[:, [0, 23]], obs[:, [0, 23]]),
            "interior": cover(v[:, 1:-1], obs[:, 1:-1]),
        }
        for k, v in ranges.items()
    }
    return scores, intervals
