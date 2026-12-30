"""Sequentially accept only response learned on earlier, completed periods."""

import sys
from pathlib import Path

import numpy as np
from replicate import ends, inputs, save


def learn(local, change):
    ok = np.isfinite(local) & np.isfinite(change)
    n = int(ok.reshape(len(local), -1).any(axis=1).sum())
    if n < 7:
        return 0.0, n
    a, b = local[ok], change[ok]
    var = b @ b
    scale = np.clip(-(a @ b) / var, 0.0, 1.0) if var > 0.0 else 0.0
    return float(n / (n + 14) * scale), n


def weights(error, contrast, group, cut):
    # Day zero launches end at issue number fourteen. Today is never included.
    last = cut - 14
    weight = np.zeros((3, len(group), 14))
    if last < 0:
        return weight
    t = slice(max(0, last - 27), last + 1)
    all_weights, _ = learn(error[t, group], contrast[t, group])
    for j, s in enumerate(group):
        local = error[t, s]
        dx = contrast[t, s]
        weight[0, j] = learn(local, dx)[0]
        for days in (slice(None, 7), slice(7, None)):
            weight[1, j, days] = learn(local[:, days], dx[:, days])[0]
        weight[2, j] = all_weights
    return weight


def run(root):
    a = inputs(root)
    clock = a["times"]
    assert np.all(np.diff(clock) == 86400)
    x = a["confidence"]
    change = a["pooled_confidence"] - x
    target = a["truth"]
    grouped = target.reshape(*x.shape[:2], 14, 24)
    ok = np.isfinite(grouped)
    n = ok.sum(axis=-1)
    assert ((n >= 18) | (n == 0)).all()

    def daily(z):
        summed = np.where(ok, z.reshape(grouped.shape), 0.0).sum(axis=-1)
        return np.where(n >= 18, summed / np.maximum(n, 1), np.nan)

    err = daily(x - target)
    gap = daily(change)
    variants = {k: x.copy() for k in ("earned", "weekly", "regional")}
    diagnostics = {"first_positive": None, "nonzero_station_starts": 0}
    for i in range(len(clock)):
        if i >= 14:
            assert clock[i - 14] + 14 * 86400 == clock[i]
        for group in ends(root):
            w = weights(err, gap, group, i)
            if i % 14 == 0:
                unseen = err.copy()
                unseen[max(0, i - 13) :] = 9999.0
                np.testing.assert_array_equal(w, weights(unseen, gap, group, i))
            if w[0].max() > 0:
                if diagnostics["first_positive"] is None:
                    diagnostics["first_positive"] = int(clock[i])
                diagnostics["nonzero_station_starts"] += int((w[0, :, 0] > 0).sum())
            for j, name in enumerate(variants):
                variants[name][i, group] += (
                    np.repeat(w[j], 24, axis=1) * change[i, group]
                )
    diagnostics["full_issues_matured"] = len(clock) - 14
    diagnostics["minimum_seven_matured"] = len(clock) - 20
    save(root, "earned", a, variants, diagnostics)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
