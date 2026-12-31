"""Test log-flow pulses, analogous shapes and non-river controls causally."""

from math import log

import numpy as np
from flow_memory import H, hours, means

TRIALS = ("level", "held", "lag", "fixed", "analog", "agree", "shape_agree")


def common(a, b):
    return np.sign(a) * np.minimum(np.abs(a), np.abs(b)) * (a * b > 0)


def fit(q, c, lag):
    # Each pair uses the earlier change in discharge to anticipate the later
    # concentration change. Calendar gaps never become adjacent samples.
    items = [
        (q[i - lag] - q[i - lag - 1], c[i] - c[i - 1])
        for i in sorted(c)
        if i - 1 in c and i - lag in q and i - lag - 1 in q
    ]
    if len(items) < 12:
        return None
    x, y = np.array(items).T
    if np.sum(x * x) < 1.0e-10:
        return None
    w = float(x @ y / (x @ x))
    change = np.abs(y - w * x) - np.abs(y)
    if any(part.sum() >= 0 for part in np.array_split(change, 2)):
        return None
    return float(np.mean(change)), lag, w


def learn(q, c, n):
    options = [item for k in range(1, 8) if (item := fit(q, c, k)) is not None]

    def extrapolate(result):
        if result is None:
            return np.zeros(n)
        _, lag, w = result
        return np.cumsum(
            [
                w * (q[j - lag] - q[j - lag - 1])
                if j - lag in q and j - lag - 1 in q
                else 0.0
                for j in range(1, n + 1)
            ]
        )

    best = min(options, default=None)
    lag = extrapolate(best)
    fixed = extrapolate(fit(q, c, 3))

    def features(i):
        if all(j in q for j in (i, i - 1, i - 2)):
            return np.array([q[i], q[i] - q[i - 1], q[i - 1] - q[i - 2]])
        return None

    old = [
        (features(k), v - c[k], k)
        for i, v in c.items()
        if (k := i - 1) in c and features(k) is not None
    ]
    updates = []
    for j in range(n):
        trial = features(j)
        if trial is None or len(old) < 5:
            updates.append(0.0)
            continue
        neighbors = sorted(
            old, key=lambda row: (np.sum((trial - row[0]) ** 2), row[2])
        )[:5]
        updates.append(float(np.median([x[1] for x in neighbors])))
    return (lag, fixed, np.cumsum(updates)), {
        "lag": best[1] if best else None,
        "slope": best[2] if best else None,
        "analogues": len(old),
    }


def future(t, x, n):
    if not (
        t[0] == 0
        and np.all(np.diff(t) > 0)
        and np.max(np.diff(t)) <= 6
        and t[-1] > 25 * (n - 1)
        and np.all(np.isfinite(x))
        and np.min(x) > 0
    ):
        return None
    # Input clocks end at 336h. Only the final partial 25h block can extend
    # past that time. The interpolator retains the terminal discharge there.
    z = np.interp(np.arange(n * 25 + 1), t, x)
    return {
        i + 1: log(v)
        for i, v in enumerate(((z[:-1] + z[1:]) / 2).reshape(n, 25).mean(axis=1))
    }


def proposals(issue, pub, targets, f, ec, rivers):
    ref = np.array(f["envelope_steady"])
    original = dict.fromkeys(TRIALS, ref)
    h = (targets - issue) / H
    n = int(np.ceil(h[-1] / 25))
    if len(rivers) != 2 or any(len(u) == 0 for u in [ec[0], *[r[0] for r in rivers]]):
        return original, {}
    end = min(ec[0][-1], *(r[0][-1] for r in rivers))
    if not 0 <= issue - end <= 25 * H:
        return original, {}

    def hourly(t, x):
        if not (t[-1] <= issue and np.all(np.diff(t) > 0) and np.isfinite(x).all()):
            raise ValueError("invalid sensor history")
        return {
            -i: float(u.mean())
            for i in range(28)
            if (u := hours(t, x, end - i * 25 * H)) is not None
        }

    c = hourly(*ec)
    if len(c) < 15 or 0 not in c:
        return original, {}
    width = np.ptp(list(c.values()))
    motions = []
    reports = []
    for ts, x, axis, flow in rivers:
        past = {i: log(v) for i, v in hourly(ts, x).items() if v > 0}
        upcoming = future((axis - issue) / H, flow, n)
        if len(past) < 15 or 0 not in past or upcoming is None:
            return original, {}
        preds, diag = learn(past | upcoming, c, n)
        motions.append(preds)
        reports.append(diag)

    baseline = np.array(f["lasting"])
    slow = means(h, baseline)
    steady = baseline + slow[0] - slow
    lag, fixed, analog = motions[0]
    choices = {"level": steady, "held": np.asarray(f["hold"])}
    for method, v in (
        ("lag", lag),
        ("fixed", fixed),
        ("analog", analog),
        ("agree", common(lag, motions[1][0])),
        ("shape_agree", common(analog, motions[1][2])),
    ):
        step = np.clip(v, -width, width)
        choices[method] = steady + np.interp(h, np.arange(n + 1) * 25, np.r_[0.0, step])
    blend = np.clip(((targets - pub) / H - 24) / 25.0, 0.0, 1.0)
    out = {
        k: np.maximum(0.0, ref + blend * (value - ref)) for k, value in choices.items()
    }
    for z in out.values():
        assert np.isfinite(z).all() and np.array_equal(z[blend == 0], ref[blend == 0])
    return out, {"age": int(issue - end), "blocks": len(c), "sites": reports}
