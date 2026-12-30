"""Is an unchanging net release compatible with one middle volume and common pixels?"""

import math
import numpy as np
from outlet_sources import emit, read, FLOOD, clocks
from rebank_inputs import FIXED, GEO, scene
from cell_owner import geometry
from area_receipt import footprint
from net_loss import first_majority, critical_volume
from storage216 import Storage
from optics216 import visible
from compare import pixel_area

DATES = FLOOD[1:4]


def threshold(matrix, levels, alpha):
    """Pixel transition elevation at fractional occupancy strictly above alpha."""
    if not 0.0 < alpha < 1.0:
        raise ValueError("Expected a fractional occupancy")
    a = matrix.tocsr()
    result = np.full(a.shape[0], np.inf)
    assert (
        a.shape[1] == len(levels)
        and np.all(a.data >= 0.0)
        and np.isfinite(levels).all()
    )
    # Keep each row separate to avoid cancellation in cumulative area.
    for start in range(0, a.shape[0], 8192):
        sl = a[start : start + 8192]
        n = sl.shape[0]
        size = np.diff(sl.indptr)
        width = int(max(size))
        if not width:
            continue
        assert width <= 256
        line = np.repeat(np.arange(n), size)
        column = np.arange(len(line)) - sl.indptr[line]
        wet = np.full((n, width), np.inf)
        wt = np.zeros_like(wet)
        wet[line, column] = levels[sl.indices]
        wt[line, column] = sl.data
        idx = wet.argsort(axis=1, kind="stable")
        cumulative = np.cumsum(np.take_along_axis(wt, idx, axis=1), axis=1)
        assert np.all(cumulative[:, -1] < 1.0000001)
        eligible = cumulative[:, -1] > alpha
        first = idx[np.arange(n), (cumulative > alpha).argmax(axis=1)]
        result[start + np.nonzero(eligible)[0]] = wet[np.arange(n), first][eligible]
    return result


def volume_map(g, alpha, setup=None):
    cells, w, _, _ = footprint(g) if setup is None else setup
    z = g["surface"][cells]
    physical = Storage(z, [], pixel_area)
    limit = threshold(w, z, alpha)
    if alpha == 0.5:
        assert np.array_equal(limit, first_majority(w, z))
    result = critical_volume(physical, limit)
    return result.reshape(g["use"].shape)[g["use"]]


def observe(g, day):
    use = g["use"]
    dry = g["dry"][use]
    clear, water = scene(day)
    out = {"direct": (clear[use] & dry, {"qa": water[use]})}
    if day in DATES:
        available, reference = visible(day, g["u"], g["v"], dry)
        if day in DATES[1:]:
            assert reference == read(GEO / "flags.json")["sources"][day]
        for name, (valid, _, labels) in available.items():
            if name.startswith("pair"):
                assert np.array_equal(labels["qa"][valid], water[use][valid])
                out[name] = (valid, labels)
    return out


def wet_range(flags, key, mask):
    if key == "any":
        a, b = flags["qa"][mask], flags["ledaps"][mask]
        return int((a & b).sum()), int((a | b).sum())
    n = int(flags[key][mask].sum())
    return n, n


def bracket(ordered, interval, credit=0):
    low = max(0, interval[0] - credit)
    high = min(len(ordered), interval[1] + credit)
    assert 0 <= low <= high <= len(ordered)
    # n wet iff V > threshold[n-1] and V <= threshold[n].
    a = float(np.nextafter(ordered[low - 1], np.inf)) if low else 0.0
    b = float(ordered[high]) if high < len(ordered) else math.inf
    if not math.isfinite(a) or a > b:
        return None
    return a, b


def q_range(groups, dt):
    """Intersection of the allowed linear trajectories V(t) = start - q*time."""
    if any(x is None for x in groups):
        return None
    low = 0.0
    high = math.inf
    t = (0.0, dt[0], sum(dt))
    assert min(dt) > 0.0
    for i in range(2):
        for j in range(i + 1, 3):
            elapsed = t[j] - t[i]
            low = max(low, (groups[i][0] - groups[j][1]) / elapsed)
            high = min(high, (groups[i][1] - groups[j][0]) / elapsed)
    return (low, high) if low <= high else None


def change(groups, dt):
    """Extremal Q2 - Q1 for decreasing mass with the same V1 on both intervals."""
    if any(v is None for v in groups):
        return None
    (a, b), (c, d), (e, f) = groups
    lo, hi = max(c, e), min(d, b)
    if hi < lo:
        return None
    if not math.isfinite(b):
        return {"unbounded": True}

    def delta(x, y, z):
        return (y - z) / dt[1] - (x - y) / dt[0]

    least = delta(b, lo, min(f, lo))
    most = delta(max(a, hi), hi, e)
    assert least <= most + 1.0e-10
    return dict(minimum_m3s=least, maximum_m3s=most)


def escape(ordered, counts, dt, prescribed=None):
    """Find the minimum uniform count allowance needed per picture."""

    def allows(k):
        intervals = [bracket(ordered, c, k) for c in counts]
        rates = q_range(intervals, dt)
        return rates is not None and (
            prescribed is None or rates[0] <= prescribed <= rates[1]
        )

    if allows(0):
        return 0
    left, right = 0, len(ordered)
    assert allows(right)
    while right > left + 1:
        k = (left + right) // 2
        if allows(k):
            right = k
        else:
            left = k
    assert not allows(right - 1) and allows(right)
    return right


def solve(ordered, counts, dt):
    groups = [bracket(ordered, c) for c in counts]
    rates = q_range(groups, dt)
    spread = change(groups, dt)
    free = escape(ordered, counts, dt)
    at_fixed = escape(ordered, counts, dt, FIXED)
    assert free <= at_fixed and bool(rates) == (free == 0)
    if rates is not None:
        assert math.isfinite(rates[1]) and spread is not None
        assert spread["minimum_m3s"] <= 1.0e-10 and spread["maximum_m3s"] >= -1.0e-10
        candidates = [sum(rates) / 2.0]
        if not at_fixed:
            candidates.append(FIXED)
        for q in candidates:
            t = [0.0, dt[0], sum(dt)]
            minimum = max(v[0] + s * q for v, s in zip(groups, t))
            maximum = min(v[1] + s * q for v, s in zip(groups, t))
            assert minimum <= maximum + 1.0e-7
            start = 0.5 * (minimum + maximum)
            for (a, b), s in zip(counts, t):
                assert a <= int(np.searchsorted(ordered, start - s * q)) <= b
    return dict(
        cells=len(ordered),
        counts=counts,
        constant_m3s=rates,
        change_m3s=spread,
        extra_per_date=free,
        extra_for_fixed=at_fixed,
        extra_fraction=free / len(ordered),
        fixed_fraction=at_fixed / len(ordered),
    )


def test():
    from scipy.sparse import csr_matrix
    from scipy.optimize import linprog

    x = np.array([1.0, 1.0, 2.0, 4.0, np.inf])
    assert bracket(x, (1, 1)) is None and bracket(x, (0, 0)) == (0.0, 1.0)
    assert bracket(x, (5, 5)) is None and bracket(x, (2, 2))[0] > 1.0
    increasing = [(4.0, 4.0), (3.0, 3.0), (1.0, 1.0)]
    assert change(increasing, [1.0, 1.0])["minimum_m3s"] == 1.0 and not q_range(
        increasing, [1.0, 1.0]
    )
    assert q_range([(4.0, 4.0), (3.0, 3.0), (2.0, 2.0)], [1.0, 1.0]) == (1.0, 1.0)
    assert not change([(1.0, 1.0), (2.0, 2.0), (1.0, 1.0)], [1.0, 1.0])
    matrix = csr_matrix([[0.2, 0.3, 0.5], [0.0, 0.5, 0.0], [0.0, 0.0, 0.0]])
    bed = np.array([2.0, 1.0, 3.0])
    assert np.array_equal(threshold(matrix, bed, 0.5), np.array([3.0, np.inf, np.inf]))
    for alpha in [0.25, 0.5, 0.75]:
        for h in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
            assert np.array_equal(
                threshold(matrix, bed, alpha) < h,
                matrix @ (bed < h).astype(float) > alpha,
            )
    rng = np.random.default_rng(6483)
    count = 0
    for _ in range(72):
        box = np.sort(rng.uniform(0.0, 10.0, (3, 2)), axis=1)
        u, v = rng.uniform(0.4, 2.0, 2)
        low_high = change(box, [u, v])
        objective = np.array([-1 / u, 1 / u + 1 / v, -1 / v])
        for sign, name in [(1.0, "minimum_m3s"), (-1.0, "maximum_m3s")]:
            ans = linprog(
                objective * sign, A_ub=[[-1, 1, 0], [0, -1, 1]], b_ub=[0, 0], bounds=box
            )
            assert (low_high is not None) == ans.success
            if ans.success:
                assert abs(ans.fun * sign - low_high[name]) < 1.0e-7
            count += 1
    return count


def run():
    checks = test()
    g = geometry()
    projection = footprint(g)
    data = [observe(g, d) for d in DATES]
    dt = [(clocks()[b] - clocks()[a]).total_seconds() for a, b in zip(DATES, DATES[1:])]
    rows = []
    for alpha in (0.5, 0.25, 0.75):
        v = volume_map(g, alpha, projection)
        for screen in ("pair_clear", "pair_buffer"):
            frames = [source[screen] for source in data]
            common = np.logical_and.reduce([valid for valid, _ in frames])
            for region in ("pooled", "half0", "half1"):
                take = (
                    common
                    if region == "pooled"
                    else common & (g["fold"] == int(region[-1]))
                )
                sorted_v = np.sort(v[take])
                for rule in ("qa", "ledaps", "any"):
                    labels = [wet_range(flags, rule, take) for _, flags in frames]
                    result = solve(sorted_v, labels, dt)
                    rows.append(
                        dict(
                            alpha=alpha,
                            screen=screen,
                            region=region,
                            rule=rule,
                            **result,
                        )
                    )
                    if screen == "pair_clear" and alpha == 0.5:
                        print(
                            region,
                            rule,
                            len(sorted_v),
                            result["change_m3s"],
                            result["constant_m3s"],
                            result["extra_per_date"],
                            result["extra_for_fixed"],
                        )
    emit(
        dict(
            dates=DATES,
            interval_s=dt,
            linear_program_checks=checks,
            tests=rows,
            support="Dry controls and all three dates, paired clear or with a two-pixel invalid-edge guard. Any means all possible assignments to disagreement pixels.",
            direction="Positive change means the later mean net loss exceeds the preceding one.",
        ),
        "common_volume",
    )


if __name__ == "__main__":
    run()
