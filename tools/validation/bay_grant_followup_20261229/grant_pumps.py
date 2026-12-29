"""Daily accounting proxies. No claim that a total identifies a gate opening."""

from datetime import date, timedelta

import numpy as np

from grant_direction import partitions
from grant_inputs import SITES, grid, table


def extract(month, q, offset):
    count, mean = partitions(q)
    days = date(2024, month, 1)
    ops = table()
    total = np.nansum(abs(q.reshape(-1, 96)), axis=1)
    minus = np.nansum(np.maximum(-q, 0).reshape(-1, 96), axis=1)
    ratio = minus / np.maximum(total, 1.0e-9)
    x = np.array(
        [
            ops.get((days + timedelta(days=i + offset)).isoformat(), (np.nan, np.nan))
            for i in range(len(mean))
        ]
    )
    # Scaling affects conditioning only. Products are the original reported columns.
    p, c = x.T / 1000
    ones = np.ones(len(p))
    designs = {
        "fixed": ones[:, None],
        "state": np.column_stack((ones, p)),
        "forebay": np.column_stack((ones, c)),
        "both": np.column_stack((ones, p, c)),
    }
    valid = (count >= 0.90 * 96) & np.isfinite(p + c) & (total > 0)
    return designs, np.column_stack((mean, ratio)), valid


def run(train, test):
    x, y, allowed = train
    z, u, ok = test
    teach = allowed.copy()
    teach[14:] = False
    verify = ok.copy()
    verify[:-14] = False
    support = {"fit": teach.sum(), "verify": verify.sum()}
    if teach.sum() < 10 or verify.sum() < 10:
        return support
    weights = {
        k: np.linalg.lstsq(v[teach], y[teach], rcond=None)[0] for k, v in x.items()
    }
    errors = {k: (z[k][verify] @ w) - u[verify] for k, w in weights.items()}
    scores = {k: np.sqrt(np.mean(r**2, axis=0)) for k, r in errors.items()}
    flow = u[verify, 0]
    intake = z["forebay"][verify, 1]
    r = np.corrcoef(flow, intake)[0, 1] if np.std(flow) * np.std(intake) > 0 else None
    passed = (
        r is not None
        and r > 0
        and all((scores["forebay"] < scores[c]).all() for c in ("state", "fixed"))
    )
    return support | {
        "scores": scores,
        "weights": weights,
        "correlation": r,
        "passed": passed,
    }


def experiments(raw):
    out = {}
    for hours, clock in ((8, "standard"), (7, "civil")):
        blocks = {m: grid(raw, 2024, m, hours) for m in (6, 7, 8)}
        for site in SITES:
            for offset in (-1, 0, 1):
                # The extra day is a clock stress. Never use it in a forecast.
                data = {m: extract(m, d[site][:, 0], offset) for m, d in blocks.items()}
                for m in (6, 7, 8):
                    tag = f"{site}-{clock}-{offset:+d}-{m}"
                    out[tag] = {"monthly": run(data[m], data[m])}
                    if m != 7:
                        out[tag]["frozen_july"] = run(data[7], data[m])
    return out
