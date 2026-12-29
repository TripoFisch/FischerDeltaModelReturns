"""Post-hoc weekly sensitivities for agency-independent Gridley tests."""

import numpy as np

from gl_assess import audited
from gl_forecast import line, score
from gl_source import YEARS, H, openings, save, stamp

VARIANTS = (
    "six_split",
    "increment_split",
    "late_low",
    "half_low",
    "smooth",
    "gate",
    "six_gate",
)


def options(a, i, age, leads):
    x, latest, age_q = line(a, i, age, leads)
    v, _ = audited(a)
    k = i + age - age_q
    step = leads + age

    def transfer(q, lag):
        future = q[i[:, None] + np.minimum(0, step - lag)]
        before = np.where(k >= lag, q[k - lag], np.nan)
        return future, before[:, None]

    def delta(q, lag):
        future, before = transfer(q, lag)
        return future - before

    # Back out only the low-flow contribution from the apparent total.
    # This avoids small differences between the released volume and flow.
    low = a["low"]
    quick = delta(low, 3)
    late = delta(low, 6)
    smooth = sum(delta(low, h) for h in (3, 4, 5, 6)) * 0.25
    before = delta(a["total"], 3)
    mixed = latest + delta(v["persistent"], 3) + late - quick
    x.update(
        {
            "late_low": latest + before + late - quick,
            "half_low": latest + before + 0.5 * (late - quick),
            "smooth": latest + before + smooth - quick,
            "gate": mixed,
            "six_gate": np.where((age_q <= 6)[:, None], mixed, x["split"]),
        }
    )
    return (
        {k: np.maximum(x[k], 0.0) for k in ("hold", "previous", *VARIANTS)},
        latest,
        age_q,
    )


def paired(target, pred, idx, width):
    ok = np.isfinite(target) & np.logical_and.reduce(
        [np.isfinite(v) for v in pred.values()]
    )
    count = np.max(idx) + 1
    blocks = count // width
    visible = idx < blocks * width
    bins = idx[visible] // width
    frequency = np.bincount(bins, weights=ok[visible].sum(axis=1), minlength=blocks)
    valid = frequency > 0.0
    n = valid.sum()
    out = {
        "full_calendar_blocks": blocks,
        "observed": n,
        "pairs": frequency.sum(),
        "not_in_complete_blocks": ok[~visible].sum(),
    }
    if n < 2:
        return out
    vec = np.arange(n)
    weight = np.random.default_rng(998721).choice(vec, (2000, n), replace=True)
    gone = np.array([vec[vec != j] for j in vec])
    values = {}

    def difference(metric, other, x, weights):
        def stat(y):
            total = y[weights].sum(axis=1) / frequency[valid][weights].sum(axis=1)
            return np.sqrt(total) if metric == "rmse" else total

        return stat(x) - stat(other)

    for metric in ("rmse", "mae"):

        def grouped(error, metric=metric):
            cost = error**2 if metric == "rmse" else abs(error)
            return np.bincount(
                bins,
                weights=np.where(ok, cost, 0.0)[visible].sum(axis=1),
                minlength=blocks,
            )[valid]

        ref = grouped(pred["previous"] - target)
        results = {}
        for key, value in pred.items():
            if key == "previous":
                continue
            x = grouped(value - target)
            drop = difference(metric, ref, x, gone)
            boot = difference(metric, ref, x, weight)
            results[key] = {
                "paired_difference": difference(metric, ref, x, vec[None, :])[0],
                "drop_one_range": [drop.min(), drop.max()],
                "paired_resample": np.quantile(boot, [0.025, 0.5, 0.975]).tolist(),
            }
        values[metric] = results
    out.update(values)
    return out


def evaluate(y, age, t, a, days):
    start = np.flatnonzero(t >= stamp(f"{y}-05-19"))
    if days:
        start = start[(t[start] % 86400 == 8 * H) & (t[start] <= t[-1] - 336 * H)]
    width = 14 if days else 7 * 24
    leads = np.arange(1, 337) if days else np.array([1, 2, 3, 4, 5, 6, 12])
    p, b, v = options(a, start - age, age, leads)
    target = np.pad(a["flow"], (0, int(leads.max())), constant_values=np.nan)[
        start[:, None] + leads
    ]
    out = {}
    parts = (
        {"all": leads <= 336, "day14": leads > 312}
        if days
        else {"six": leads <= 6, "twelve": leads == 12}
    )
    for k, use in parts.items():
        y0 = target[:, use]
        x = {s: m[:, use] for s, m in p.items()}
        out[k] = {
            "score": score(y0, x, b),
            "stale": score(y0, x, b, (v > 6)[:, None]),
            "sensitivity": paired(y0, x, np.arange(len(start)), width),
        }
    return out


def suite(y, civil):
    t, a, *_ = openings(y, civil)
    return {
        age: evaluate(y, age, t, a, False) | evaluate(y, age, t, a, True)
        for age in (1, 2)
    }


if __name__ == "__main__":
    for year in YEARS:
        save(
            f"correction-{year}",
            {k: suite(year, c) for k, c in (("fixed", False), ("civil", True))},
        )
