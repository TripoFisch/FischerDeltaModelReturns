"""Paired score sensitivity, with one shared change per observed timestamp."""

import math
from collections import defaultdict

DAY = 86400


def sign(x):
    return (x > 0) - (x < 0)


def mean(values):
    return math.fsum(values) / len(values)


def deleted(rows, count, total):
    # Only the remaining pairs contribute to each deletion score.
    impact = [
        (total - math.fsum(g)) / (count - len(g))
        for g in rows.values()
        if len(g) < count
    ]
    return {
        "checks": len(impact),
        "flips": sum(sign(x) * sign(total) < 0 for x in impact),
        "ties": sum(x == 0 for x in impact),
        "min": min(impact, default=None),
        "max": max(impact, default=None),
    }


def tie(total, slope, contrasts, perturbation):
    """Return a signed additive offset, or no finite tie for parallel scores."""
    if total == 0:
        return 0.0
    if slope == 0:
        return None
    offset = total / (2 * slope)
    # Substitution in the paired difference avoids squaring a large offset twice.
    shifted = [d * (s - 2 * offset * perturbation(t)) for t, d, s in contrasts]
    bound = max(
        1.0,
        abs(total),
        math.fsum(
            abs(d * s) + abs(2 * offset * d * perturbation(t)) for t, d, s in contrasts
        ),
    )
    if abs(math.fsum(shifted)) > 1e-11 * bound:
        raise ArithmeticError("tie substitution failed")
    return offset


def assess(samples):
    """Samples are (issue, lead day, measurement time, publication, ours, DSM2).

    The final two fields are signed errors, each against the same observation.
    """
    contrasts = []
    daily = defaultdict(list)
    times = defaultdict(list)
    slopes = defaultdict(list)
    obs_dates = defaultdict(list)
    starts = defaultdict(list)
    for issue, day, t, pub, a, b in samples:
        if not (math.isfinite(a) and math.isfinite(b) and issue <= pub < t):
            raise ValueError("ineligible observation")
        d, s = a - b, a + b
        contrasts.append((t, d, s))
        daily[issue, day].append((a, b))
        times[t].append(d * s)
        slopes[t].append(d)
        obs_dates[t // DAY].append(d * s)
        starts[pub // DAY].append(d * s)
    n = len(samples)
    total = math.fsum(d * s for _, d, s in contrasts)
    equal = mean([mean(g) for g in times.values()])
    out = {
        "pairs": n,
        "readings": len(times),
        "publications": len(starts),
        "windows": len(daily),
        "singletons": sum(len(g) == 1 for g in daily.values()),
        "difference": total / n,
        "equal": equal,
    }
    stable = bool(total and sign(equal) == sign(total))
    for key, groups in (("reading", times), ("day", obs_dates), ("release", starts)):
        r = deleted(groups, n, total)
        out.update({key + "_" + k: v for k, v in r.items()})
        stable &= r["checks"] > 0 and r["flips"] + r["ties"] == 0
    out["stable"] = int(stable)
    weights = {k: math.fsum(g) for k, g in slopes.items()}
    out["offset"] = tie(total, math.fsum(weights.values()), contrasts, lambda t: 1)
    bound = tie(
        total,
        math.fsum(abs(v) for v in weights.values()),
        contrasts,
        lambda t: sign(weights[t]),
    )
    out["adverse"] = None if bound is None else abs(bound)
    if out["offset"] is not None:
        assert out["adverse"] <= abs(out["offset"]) + 1e-11
    for i, model in enumerate(("ours", "DSM2")):
        repeated = []
        level = []
        variation = []
        for g in daily.values():
            avg = mean([row[i] for row in g])
            level.append(len(g) * avg**2)
            if len(g) > 1:
                repeated.append(level[-1])
            variation.append(math.fsum((row[i] - avg) ** 2 for row in g))
        sse = math.fsum(row[4 + i] ** 2 for row in samples)
        assert math.isclose(sse, math.fsum(level) + math.fsum(variation), rel_tol=1e-12)
        multi = math.fsum(repeated) + math.fsum(variation)
        out[model + "_multi_level"] = math.fsum(repeated) / multi if multi else None
        out[model + "_rmse"] = math.sqrt(sse / n)
        out[model + "_level"] = math.fsum(level) / sse if sse else None
        out[model + "_variation_rmse"] = math.sqrt(math.fsum(variation) / n)
    return out
