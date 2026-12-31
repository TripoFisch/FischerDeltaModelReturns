"""Check a local salt tide on earlier, disjoint blocks inside the admitted history."""

import numpy as np
from fdmr_runner import baselines
from salinit import H
from trust_delta import blocks, scale

TRIALS = ("amount", "switch", "shape_only")


def bounded(error, change):
    """L1 fit for a blend between the forecast and the reconstructed tide."""
    weight = np.abs(change)
    useful = weight > 1e-10
    if not np.any(useful):
        return 1.0
    values = error[useful] / change[useful]
    order = np.argsort(values)
    cumulative = np.cumsum(weight[useful][order])
    return float(
        np.clip(
            values[order[np.searchsorted(cumulative, cumulative[-1] / 2)]], 0.0, 1.0
        )
    )


def reconstruct(ts, x, start, age, when):
    include = (ts < start) & (ts <= start - age)
    tt, y = ts[include], x[include]
    fit = baselines.fit_tide(tt, y, start)
    recent = tt >= start - 25 * H
    if fit is None or np.count_nonzero(recent) < 3:
        return None
    vector = fit[0][1:]
    past = baselines.harmonics(tt - start)[:, 1:] @ vector
    factor = scale(blocks(tt, y, past, start))
    offset = np.median(y[recent] - factor * past[recent])
    return np.maximum(
        0.0, offset + factor * (baselines.harmonics(when - start)[:, 1:] @ vector)
    )


def rehearsal(ts, x, issue, aligned):
    if not (
        len(ts) == len(x)
        and len(ts) > 0
        and ts[-1] <= issue
        and np.all(np.diff(ts) > 0)
    ):
        raise ValueError("invalid admitted history")
    end = int(ts[-1])
    age = issue - end
    checks = []
    for i in range(3):
        start = end - (i + 1) * 25 * H
        rows = [(t, err) for t, _, err, _, _ in aligned if start < t <= start + 25 * H]
        if len(rows) < 12 or rows[-1][0] - rows[0][0] < 12 * H:
            continue
        when = np.array([t for t, _ in rows], dtype=np.int64)
        ii = np.searchsorted(ts, when)
        assert np.array_equal(ts[ii], when) and np.all(np.diff(when) > 0)
        tide = reconstruct(ts, x, start, age, when)
        if tide is None:
            continue
        y = x[ii]
        error = np.array([e for _, e in rows])
        move = tide - y + error
        trial = float(np.mean(np.abs(tide - y)))
        control = float(np.mean(np.abs(error)))
        checks.append(
            {
                "lag": i,
                "n": len(rows),
                "mae_tide": trial,
                "mae_model": control,
                "amount": bounded(error, move),
                "shape_only": bounded(error - error.mean(), move - move.mean()),
            }
        )
    return checks


def combine(h, model, lasting, checks):
    if len(checks) < 2:
        return dict.fromkeys(TRIALS, lasting), None
    levels = {
        k: float(np.median([d[k] for d in checks])) for k in ("amount", "shape_only")
    }
    levels["switch"] = float(
        sum(d["mae_tide"] < d["mae_model"] for d in checks) > len(checks) / 2
    )
    curves = {}
    change = lasting - model
    weight = np.clip(2.0 - h / 25.0, 0.0, 1.0)
    for name, value in levels.items():
        changed = change if name != "shape_only" else change - change[h < 25].mean()
        proposal = np.maximum(0.0, lasting - weight * (1.0 - value) * changed)
        assert np.isfinite(proposal).all() and np.array_equal(
            proposal[h >= 50], lasting[h >= 50]
        )
        curves[name] = proposal
    return curves, levels
