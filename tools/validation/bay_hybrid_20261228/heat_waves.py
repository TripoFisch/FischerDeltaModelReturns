"""Pre-issue, station-independent tidal heat hypotheses. Times in hours from issue."""

import numpy as np

T = 12.4206
BEAT = 1 / (1 / 12 - 1 / T)
PAIRS = (T, 24.0)
FOUR = (*PAIRS, 12.0, BEAT)
HOURS = np.arange(1, 337)
ARMS = ("beat", "pair", "both", "lunar", "fade", "reverse")


def wave(t, periods):
    q = 2 * np.pi * np.asarray(t)[:, None] / periods
    return np.concatenate((np.cos(q), np.sin(q)), axis=1)


def fit(h, x, first, last, periods, days):
    """Keep one phase reference across disjoint curves, even if clocks have holes."""
    ok = (h > first) & (h <= last)
    hours = h[ok]
    day = ((last - hours) // 24).astype(int)
    if (np.bincount(day) >= 18).sum() < days:
        return None
    rel = (hours - last) / (last - first)
    terms = [np.ones(len(rel)), rel] + ([rel**2] if len(periods) > 2 else [])
    mat = np.column_stack([*terms, wave(hours, periods)])
    out, _, rank, _ = np.linalg.lstsq(mat, x[ok], rcond=None)
    if rank != mat.shape[1]:
        return None
    return out[len(terms) :].reshape(2, -1).T


def split(h, x, length, required):
    dt = 24 * length
    a = fit(h, x, -2 * dt, -dt, FOUR, required)
    b = fit(h, x, -dt, 0, FOUR, required)
    if a is None or b is None:
        return None
    pooled = fit(h, x, -2 * dt, 0, FOUR, 2 * required)
    if pooled is None:
        return None
    direction = pooled / np.maximum(
        np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12
    )
    projection = np.minimum((a * direction).sum(1), (b * direction).sum(1))
    amp = np.where((a * b).sum(1) > 0, np.maximum(projection, 0.0), 0.0)
    return amp[:, None] * direction


def offsets(h, x):
    """Additive corrections to a forecast already containing 24 h and M2 waves."""
    assert h[-1] <= 0 and np.all(np.diff(h) > 0)
    result = np.zeros((len(HOURS), len(ARMS)))
    w = fit(h, x, -168, 0, PAIRS, 0)
    if w is None:
        return result
    delta = (wave(HOURS, FOUR) - wave(h[-1:], FOUR)).reshape(-1, 2, 4)
    slow = split(h, x, 45, 30)
    fast = split(h, x, 30, 20)
    if slow is not None:
        result[:, 0] = delta[:, :, 3] @ slow[3]
    if fast is not None:
        result[:, 1] = delta[:, :, 0] @ (fast[0] - w[0]) + delta[:, :, 2] @ fast[2]
    if slow is not None and fast is not None:
        result[:, 2] = result[:, 0] + result[:, 1]
    old = fit(h, x, -336, -168, PAIRS, 5)
    if old is not None:
        share = np.maximum(0, 2 * (old * w).sum(1)) / np.maximum(
            1e-16, (w * w + old * old).sum(1)
        )
        future = wave(HOURS, PAIRS).reshape(-1, 2, 2)
        amp = (future * w.T).sum(1)
        # Reduce the future term. Preserve the exact temperature at observation.
        decay = np.minimum(1, share) ** ((HOURS[:, None] - h[-1]) / 168.0)
        result[:, 3] = amp[:, 0] * (decay[:, 0] - 1)
        result[:, 4] = (amp * (decay - 1)).sum(1)
        result[:, 5] = -amp[:, share <= 0].sum(1)
    return result


def check():
    h = np.arange(-2160, 0)
    h = h[(h % 24 >= 4) & (h % 19 != 3)]
    pure = wave(h, [T]) @ np.array([0.8, 0.3])
    d = offsets(h, pure)
    np.testing.assert_allclose(d, 0.0, atol=1.0e-10)
    weights = np.array([0.8, 0.3, 1.0, 0.4, 0.0, 0.0, 0.0, 0.6])
    hot = 20.0 + (h / 800.0) ** 2 + wave(h, FOUR) @ weights
    for days in (30, 45):
        np.testing.assert_allclose(
            split(h, hot, days, 20), weights.reshape(2, -1).T, atol=1.0e-10
        )
    np.testing.assert_array_equal(offsets(h[-142:], hot[-142:]), 0.0)
    print(
        "passed pure lunar alias, joint waves on a quadratic trend and missing support"
    )


if __name__ == "__main__":
    check()
