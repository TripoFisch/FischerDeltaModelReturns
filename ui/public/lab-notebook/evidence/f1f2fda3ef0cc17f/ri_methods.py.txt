"""Portable correction hypotheses. No future observations or later model runs."""

import numpy as np

DAY = np.arange(1, 15)
CHAINS = (np.arange(5), np.arange(5, 8))
CLIP = 1.5


def pool(z, axis=-1, minimum=1):
    # Avoid all-NaN warnings and leave unsupported estimates missing.
    a = np.moveaxis(z, axis, -1)
    n = np.isfinite(a).sum(-1)
    x = np.sort(a, axis=-1)
    ii = np.maximum(n - 1, 0)

    def take(index):
        return np.take_along_axis(x, index[..., None], axis=-1)[..., 0]

    return np.where(n >= minimum, 0.5 * (take(ii // 2) + take(n // 2)), np.nan)


def known(index, history, previous, delay):
    """At most seven distinct verification dates. For each date, at most seven prior forecast ages."""
    assert delay in (0, 1, 2)
    assert history.shape == (9, 14) and previous.shape == (len(index) - 1, 9, 14)
    j = index[-1]
    available = np.arange(j - delay - 6, j - delay + 1)
    ages = np.arange(1, 8)
    source = available[:, None] - ages
    gaps = np.flatnonzero(np.diff(index) > 1)
    begin = gaps[-1] + 1 if gaps.size else 0
    starts = {d: n for n, d in enumerate(index[:-1]) if n >= begin}
    table = np.full((9, 7, 7), np.nan)
    pairs = []
    for i, d in enumerate(available):
        for k, s in enumerate(source[i]):
            if s not in starts:
                continue
            assert s < d <= j - delay and 1 <= d - s <= 7
            value = history[:, d - j + 13]
            table[:, i, k] = value - previous[starts[s], :, k]
            pairs.append([int(s), int(d), k + 1])
    return table, pairs


def trend(table):
    """Estimate additional error per unit of lead response on a given observed day."""
    h = 1 - np.exp(-np.arange(1, 8) / 3)
    valid = np.isfinite(table)
    count = valid.sum(2)

    def mean(x):
        return np.where(valid, x, 0).sum(-1) / np.maximum(count, 1)

    x = h - mean(h)[..., None]
    y = table - mean(table)[..., None]
    den = mean(x * x)
    centered = np.where(count >= 3, mean(x * y) / np.maximum(den, 0.01), np.nan)
    origin = np.where(
        count >= 3, mean(table * h) / np.maximum(mean(h * h), 0.01), np.nan
    )
    return centered, origin


def profile(n):
    # Position on a chain of gauges stands for normalized contact distance.
    # This is a diagnostic coordinate, not a residence-time measurement.
    z = np.linspace(0, 1, n)
    head = np.exp(-z)
    return np.column_stack([head, 1 - head])


def inversion(matrix, r, penalty=0.25):
    use = np.isfinite(r)
    if use.sum() < 2:
        return np.full(2, np.nan)
    a = matrix[use]
    p = np.linalg.solve(a.T @ a + np.eye(2) * penalty, a.T @ r[use])
    return np.clip(p, -CLIP, CLIP)


def chain_effect(v, k, delayed=False):
    # All dates align to one daily clock unless testing a one-day transit lag.
    # In that test downstream sites sample the previous arriving release signal.
    n = len(k)
    z = v[k].copy()
    b = profile(n)
    if delayed:
        # Compare the last six upstream dates to the next six downstream dates.
        shifts = np.linspace(0, 1, n) >= 0.5
        z = np.stack(
            [a[1:] if flag else a[:-1] for a, flag in zip(z, shifts, strict=True)]
        )
    common = pool(z, axis=0, minimum=2)
    sign = np.sign(z)
    agree = np.where(np.isfinite(sign), sign, 0).sum(0)
    clear = np.where(np.abs(agree) >= 2, common, np.nan)

    def against(a):
        omit = np.array([pool(np.delete(z, i, 0), axis=0, minimum=2) for i in range(n)])
        return np.broadcast_to(a, (n, len(a))), omit

    shared, leave = against(common)
    inv = np.stack([inversion(b, u) for u in z.T]).T
    components = pool(inv, minimum=2)
    omitted = []
    for i in range(n):
        other = z.copy()
        other[i] = np.nan
        parts = np.stack([inversion(b, u) for u in other.T]).T
        omitted.append(b[i] @ pool(parts, minimum=2))
    total = b @ components
    head = components[0] * b[:, 0]
    plausible = np.sign(head) == np.sign(pool(clear, minimum=2))
    return {
        "shared": pool(shared, minimum=2),
        "leave": pool(leave, minimum=2),
        "consensus": np.full(n, pool(clear, minimum=2)),
        "exchange": total,
        "head": np.where(plausible, head, np.nan),
        "outside": np.array(omitted),
    }


def correction(table):
    """Columns chronologically order verifying dates, then forecast ages."""
    assert table.shape == (9, 7, 7)
    r = table.clip(-CLIP, CLIP)
    daily = pool(r)
    local = pool(daily, minimum=2)
    short = pool(r[:, :, 0], minimum=2)
    a, b = trend(r)
    centered = pool(a, minimum=2)
    drift = pool(b, minimum=2)
    parts = {}
    for k in CHAINS:
        for delayed in (False, True):
            z = chain_effect(daily, k, delayed)
            suffix = "_delay" if delayed else ""
            for label, vals in z.items():
                name = label + suffix
                if name not in parts:
                    parts[name] = np.zeros(9)
                parts[name][k] = vals
    # Time scales are alternatives, held fixed before later comparisons.
    build = 1 - np.exp(-DAY / 3)
    fade = np.exp(-DAY / 7)
    fixed = np.ones_like(build)

    def expand(v, w=build):
        return np.clip(np.where(np.isfinite(v), v, 0), -CLIP, CLIP)[:, None] * w

    result = {
        "base": np.zeros((9, 14)),
        "recent": expand(short, fixed),
        "local": expand(local, fixed),
        "fading": expand(local, fade),
        "repeated": expand(short, build * 2),
        "age": expand(centered),
        "age_half": expand(centered, 0.5 * build),
        "origin": expand(drift),
        "origin_half": expand(drift, 0.5 * build),
    }
    for name, v in parts.items():
        result[name] = expand(v)
        if name in ("exchange", "exchange_delay"):
            result[name + "_quick"] = expand(v, build * np.exp(-DAY / 3))
            result[name + "_slow"] = expand(v, build * np.exp(-DAY / 10))
    return result


def exercise():
    # Perturb only the observation target. Omitting that target must be exact.
    for n in (3, 5):
        b = profile(n)
        for j in (-1.0, 1.0):
            for u in ([j, 0.0], [0.0, j]):
                np.testing.assert_allclose(
                    inversion(b, b @ u, 0.0), u, rtol=0, atol=1e-12
                )
    k = np.arange(1, 8)
    p = np.broadcast_to(0.3 + 0 * k, (9, 7, 7))
    a, b = trend(p)
    np.testing.assert_allclose(a, 0, atol=1e-12)
    p = np.broadcast_to(1 - np.exp(-k / 3), (9, 7, 7))
    a, b = trend(p)
    np.testing.assert_allclose(a, 1, atol=1e-12)
    np.testing.assert_allclose(b, 1, atol=1e-12)
    r = np.random.default_rng(6553).normal(size=(9, 7, 7))
    r[1:3, 0] = np.nan
    u = correction(r)
    reverse = correction(-r)
    for name, z in u.items():
        np.testing.assert_allclose(z, -reverse[name], atol=1e-12)
    for i in range(9):
        new = r.copy()
        new[i] += 3
        changed = correction(new)
        for name in ("outside", "leave", "outside_delay", "leave_delay"):
            np.testing.assert_array_equal(u[name][i], changed[name][i])
    for x in correction(np.full_like(r, np.nan)).values():
        assert not x.any()
    return len(u)


if __name__ == "__main__":
    print("Synthetic checks", exercise())
