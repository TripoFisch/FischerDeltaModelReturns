"""Full-trajectory scenario bands and evidence that survives gauge stress."""

from __future__ import annotations

from datetime import UTC, datetime

import numpy as np

from hp_measures import GROUPS, LIMITS, PAIR, event, longest, quartiles
from hp_models import SETS, uncertainty
from hp_sources import DAY, SITES


def distribution(y, z):
    # Empirical CRPS via the sum of sorted sample ranks.
    lo, hi = np.quantile(z, [0.1, 0.9], axis=1, method="inverted_cdf")
    width = hi - lo
    interval = width + 10 * (np.maximum(lo - y, 0) + np.maximum(y - hi, 0))
    n = z.shape[1]
    rank = 2 * np.arange(n) + 1 - n
    offset = np.sum(rank[None, :, None] * np.sort(z, axis=1), axis=1) / (n * n)
    crps = np.mean(abs(z - y[:, None]), axis=1) - offset
    return np.stack(
        [lo <= y, y <= hi, (lo <= y) & (y <= hi), width, interval, crps], axis=-1
    )


def summary(z, v):
    x = z[v]
    if not len(x):
        return None
    assert len(x.shape) == 2 and np.isfinite(x).all()
    return {
        "n": len(x),
        "too_cold": 1 - x[:, 0].mean(),
        "too_warm": 1 - x[:, 1].mean(),
        "coverage": x[:, 2].mean(),
        "width": x[:, 3].mean(),
        "score": x[:, 4].mean(),
        "crps": x[:, 5].mean(),
    }


def scores(lib, f, obs, v):
    y = obs["temp"]
    out = {key: {"prob": {}, "level": {}, "joint": {}} for key in SETS}
    cells = {k: np.full((*y.shape, 6), np.nan) for k in SETS}
    for j, s in enumerate(SITES):
        for key, (t, q) in uncertainty(f, j, lib):
            actual = y[:, j]
            ok = v[:, j] & np.isfinite(t).all(1)
            assert np.array_equal(ok, v[:, j])
            cells[key][:, j] = distribution(actual, t)
            row = {}
            for name, (cut, sign) in LIMITS.items():
                b = (actual - cut) * sign > 0
                a = (t - cut) * sign > 0
                p = a.mean(axis=1)
                row[name] = {
                    "daily": event(p, b, ok),
                    "day14": event(p[:, -1], b[:, -1], ok[:, -1]),
                    "three_days": event(
                        (longest(a) >= 3).mean(axis=1), longest(b) >= 3, ok.all(axis=-1)
                    ),
                }
            out[key]["prob"][s] = row
            if j not in PAIR:
                continue
            k, _ = PAIR[j]
            low, high = quartiles(j)
            measured = obs["flow"][:, k]
            mask = ok & np.isfinite(measured) & np.isfinite(q).all(axis=1)
            d = {}
            for mode, cut, sense in (("low", low, -1), ("high", high, 1)):
                good = (measured - cut) * sense > 0
                hit = (q - cut) * sense > 0
                tag = d[mode] = {"flow": event(hit.mean(axis=1), good, mask)}
                for code, (threshold, direction) in LIMITS.items():
                    p = (hit & ((t - threshold) * direction > 0)).mean(axis=1)
                    tag[code] = event(
                        p, good & ((actual - threshold) * direction > 0), mask
                    )
            out[key]["joint"][s] = d
    for name, s in GROUPS.items():
        mask = v[:, s]
        for key, a in cells.items():
            x = a[:, s]
            row = {
                "all": summary(x, mask),
                "day14": summary(x[..., -1, :], mask[..., -1]),
                "week2": summary(x[..., 7:, :], mask[..., 7:]),
                "leads": [summary(x[..., i, :], mask[..., i]) for i in range(14)],
            }
            out[key]["level"][name] = row
    return out


def sensors(f, obs, v, times):
    out = {}
    for j, site in enumerate(SITES):
        d = {}
        a = obs["temp"][:, j]
        b = f["t_branch_blend"][:, j]
        u = obs["hourly"][:, j]
        w = f["hour_cycle_branch_blend"][:, j]
        v0 = v[:, j]
        for code, (c, sign) in LIMITS.items():
            alert = (b - c) * sign > 0
            seen = (a - c) * sign > 0
            primary = event(alert, seen, v0)
            clean = v0 & obs["clean"][:, j]
            far = clean & (abs(a - c) > 0.3)
            m = v0 & np.isfinite(u).all(axis=-1) & np.isfinite(w).all(axis=-1)
            count = np.sum((u - c) * sign > 0, axis=-1)
            p = np.sum((w - c) * sign > 0, axis=-1) >= 6
            # One contradictory sample can alter a six-hour alert only at five or six.
            stable = m & ~np.isin(count, (5, 6))
            bad = np.argwhere(seen & ~alert & clean)
            by_day = {}
            for k, i in bad:
                key = int(times[k] + (i + 1) * DAY)
                err = abs(a[k, i] - b[k, i])
                if key not in by_day or by_day[key][0] < err:
                    by_day[key] = (err, k, i)
            biggest = sorted(by_day.items(), key=lambda pair: -pair[1][0])[:4]
            worst = [
                {
                    "end": datetime.fromtimestamp(day, UTC).isoformat(),
                    "lead_day": int(i + 1),
                    "predicted": b[k, i],
                    "observed": a[k, i],
                    "error": e,
                }
                for day, (e, k, i) in biggest
            ]
            d[code] = {
                "all": primary,
                "clean": event(alert, seen, clean),
                "clean_far": event(alert, seen, far),
                "offsets": [
                    event(alert, (a + change - c) * sign > 0, v0)
                    for change in (-0.3, 0.3)
                ],
                "six": event(p, count >= 6, m),
                "six_one_sample_stable": event(p, count >= 6, stable),
                "distinct_clean_missed_days": len(by_day),
                "largest_clean_misses": worst,
            }
        out[site] = d
    return out
