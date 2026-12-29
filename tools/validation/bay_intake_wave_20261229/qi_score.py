"""Compare matching dates and distinguish arrival support from fallback."""

import numpy as np


def compare(truth, p, dates, mask):
    ok = np.isfinite(truth) & np.isfinite(np.stack(list(p.values()))).all(0) & mask
    times = dates[ok]
    if not len(times):
        return {"n": 0}
    unique, labels, total = np.unique(times, return_inverse=True, return_counts=True)
    observed = truth[ok]
    rows = {}
    for k, v in p.items():
        e = v[ok] - observed
        rows[k] = {
            "rmse": np.sqrt(np.mean(e**2)),
            "mae": abs(e).mean(),
            "bias": e.mean(),
            "date_rmse": np.sqrt((e**2 / total[labels]).sum() / len(unique)),
        }
    return {"n": len(times), "distinct_hours": len(unique), "scores": rows}


def symptoms(truth, p, stamp, offset):
    ok = np.isfinite(truth).all(1) & np.isfinite(np.stack(list(p.values()))).all((0, 2))

    def hot(a):
        return (a > 17.5 + 1e-10).sum(1) >= 6

    actual = hot(truth[ok] + offset)
    score = {}
    for k, v in p.items():
        flag = hot(v[ok])
        score[k] = {"miss": (actual & ~flag).sum(), "false": (~actual & flag).sum()}
    dates = stamp[ok, -1]
    assert len(np.unique(dates)) == len(dates)
    return {"n": ok.sum(), "distinct_hot_dates": actual.sum(), "scores": score}


def evaluate(h, j, v, bad, p, dest):
    span = 2 if dest == "ORF" else 5
    lead = np.arange(1, 337)
    i = j[:, None] + lead
    truth = v[dest][i]
    dates = h[i]
    flags = bad[dest][i]
    assert (i > j[:, None]).all()
    spaced = []
    for r, k in enumerate(j):
        if not spaced or k - j[spaced[-1]] >= 336:
            spaced.append(r)
    sparse = np.zeros(len(j), bool)
    sparse[spaced] = True
    selection = {
        "arrival": lead <= span,
        "first": lead == 1,
        "six": lead <= 6,
        "twelve": lead <= 12,
        "day1": lead <= 24,
        "day14": lead > 312,
        "all": lead > 0,
        "unflagged": (lead <= 12)
        & ~flags
        & np.isfinite(truth[:, :12]).all(1, keepdims=True)
        & ~flags[:, :12].any(1, keepdims=True),
        "spaced": (lead <= 12) & sparse[:, None],
    }
    checks = {k: compare(truth, p, dates, m) for k, m in selection.items()}
    if dest == "FRA":
        for key, window in (("early", slice(0, 24)), ("late", slice(-24, None))):
            checks[key] = {
                t: symptoms(
                    truth[:, window],
                    {k: a[:, window] for k, a in p.items()},
                    dates[:, window],
                    offset,
                )
                for t, offset in (("raw", 0.0), ("warm", 0.3), ("cold", -0.3))
            }
    return checks
