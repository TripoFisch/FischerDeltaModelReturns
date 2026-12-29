"""Compare matched episodes, high-day warnings and all empirical traces."""

from __future__ import annotations

import numpy as np
from ph_metrics import valid
from ph_sources import pars
from scipy.optimize import linear_sum_assignment
from scipy.signal import find_peaks


def threshold():
    return np.asarray(pars()["historical"]["q95"][1:3])


def classify(hi, support):
    # Ignore interruptions of at most six *measured* low hours when
    # reporting episodes. Never bridge an unobserved hour.
    idx = np.flatnonzero(hi & support)
    out = []
    for i in idx:
        if out and i - out[-1][1] <= 7 and support[out[-1][1] : i + 1].all():
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return out


def longest(mask):
    changes = np.diff(np.r_[0, mask.astype(int), 0])
    return int(
        max(np.flatnonzero(changes < 0) - np.flatnonzero(changes > 0), default=0)
    )


def episodes(target, candidate, cut, v):
    obs, pred = target >= cut, candidate >= cut
    a, b = classify(obs, v), classify(pred, v)
    overlaps = np.zeros((len(a), len(b)))
    for i, (x, y) in enumerate(a):
        for j, (u, w) in enumerate(b):
            hits = obs & pred & v
            overlaps[i, j] = (
                hits[max(x, u) : min(y, w) + 1].sum() if min(y, w) >= max(x, u) else 0
            )
    ia, ib = linear_sum_assignment(-overlaps)
    paired = [(i, j) for i, j in zip(ia, ib, strict=True) if overlaps[i, j] > 0]
    timing = []
    for i, j in paired:
        l0, h0 = a[i]
        l1, h1 = b[j]
        p = l0 + np.argmax(target[l0 : h0 + 1])
        r = l1 + np.argmax(candidate[l1 : h1 + 1])
        edge = min(l0, l1) == 0 or max(h0, h1) == len(v) - 1
        timing.append(
            [int(l1 - l0), int(r - p), float(candidate[r] - target[p]), bool(edge)]
        )
    return {
        "observed": len(a),
        "predicted": len(b),
        "detected": len(paired),
        "missed": len(a) - len(paired),
        "false": len(b) - len(paired),
        "matches": timing,
        "duration_observed": longest(obs & v),
        "duration_predicted": longest(pred & v),
        "high_hours": int((obs & v).sum()),
        "miss_hours": int((obs & ~pred & v).sum()),
        "false_hours": int((~obs & pred & v).sum()),
    }


def crests(target, candidate, cut, v):
    # A crest needs 24 observed hours on each side and a prominence of
    # 10% of the earlier high-flow threshold. Retain NAs as exclusions.
    safe = np.where(v, target, -np.inf)
    peaks = find_peaks(safe, height=cut, distance=49, prominence=0.1 * cut, wlen=49)[0]
    matched = []
    censored = 0
    for p in peaks:
        if p < 24 or p >= len(v) - 24 or not v[p - 24 : p + 25].all():
            censored += 1
            continue
        start = p - 24 + int(np.argmax(candidate[p - 24 : p + 25]))
        end = start
        while end < p + 24 and candidate[end + 1] == candidate[start]:
            end += 1
        r = (start + end) // 2
        matched.append(
            [
                int(p),
                int(r),
                float(target[p]),
                float(candidate[r]),
                int(r - p),
                bool(candidate[r] >= cut),
                bool(abs(r - p) == 24),
            ]
        )
    return matched, censored


def events(y, z):
    support = valid(y)
    out = []
    for j, t in enumerate(threshold()):
        rows = []
        peaks = []
        censored = 0
        for a, b, v in zip(y[:, :, j], z[:, :, j], support, strict=True):
            summary = episodes(a, b, t, v)
            now, dropped = crests(a, b, t, v)
            peaks.extend(now)
            censored += dropped
            rows.append(summary | {"crests": now, "censored": dropped})
        err = [abs(r[4]) for r in peaks]
        hits = [r[5] for r in peaks]
        penalized = [e if hit else 48 for e, hit in zip(err, hits, strict=True)]
        entries = {
            k: sum(r[k] for r in rows)
            for k in (
                "observed",
                "predicted",
                "detected",
                "missed",
                "false",
                "high_hours",
                "miss_hours",
                "false_hours",
            )
        }
        delay = [abs(x[0]) for r in rows for x in r["matches"] if not x[3]]
        out.append(
            entries
            | {
                "eligible": len(peaks),
                "censored": censored,
                "hit": sum(hits),
                "duration_mae": np.mean(
                    [
                        abs(r["duration_observed"] - r["duration_predicted"])
                        for r in rows
                    ]
                ),
                "crest_mae": np.mean(err) if err else None,
                "onset_mae": np.mean(delay) if delay else None,
                "penalty_mae": np.mean(penalized) if err else None,
                "crest_magnitude_mae": np.mean([abs(r[2] - r[3]) for r in peaks])
                if peaks
                else None,
                "issues": rows,
            }
        )
    return out


def probabilities(obs, members):
    # members is one issue by time and gauge with traces on the first axis.
    sort = np.sort(members, axis=0)
    n = len(sort)
    rank = 2 * np.arange(n) + 1 - n
    distance = np.mean(abs(sort - obs), axis=0)
    half_spread = np.sum(rank[:, None, None] * sort, axis=0) / (n * n)
    crps = distance - half_spread
    lo, hi = np.quantile(sort, [0.1, 0.9], axis=0)
    event = obs >= threshold()
    p = np.mean(sort >= threshold(), axis=0)
    warn = p >= 0.5
    return np.stack(
        [
            crps,
            (p - event) ** 2,
            ((obs >= lo) & (obs <= hi)),
            hi - lo,
            event & ~warn,
            ~event & warn,
            p,
            event,
        ],
        axis=2,
    ).astype(float)


def uncertainty(y, traces):
    m = np.stack([probabilities(a, b) for a, b in zip(y, traces, strict=True)])

    def reduce(data, v):
        x = data[v]
        if not len(x):
            return None
        assert np.isfinite(x).all() and np.min(x[:, :, 0]) >= -1e-8
        return {
            "hours": len(x),
            "gauges": x.mean(axis=0).tolist(),
            "pooled": x.mean(axis=(0, 1)).tolist(),
            "misses": x[:, :, 4].sum(axis=0).tolist(),
            "false": x[:, :, 5].sum(axis=0).tolist(),
        }

    v = valid(y)
    return {
        "all": reduce(m, v),
        "leads": [
            reduce(m[:, i : i + 24], v[:, i : i + 24]) for i in range(0, y.shape[1], 24)
        ],
        "issues": [reduce(x, h) for x, h in zip(m, v, strict=True)],
    }
