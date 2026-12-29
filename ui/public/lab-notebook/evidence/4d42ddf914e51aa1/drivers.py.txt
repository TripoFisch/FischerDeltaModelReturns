"""Explicit retrospective substitutions. Never import this from a forecast program."""

import numpy as np

from cutoff import save
from engine import ST, N, backfill, cases, fit, get_train, physical
from evaluate import assess, observed, package


def run(k):
    w = get_train(k)
    truth = observed(k)
    base = package(ST / "baseline" / (k + ".npz"))
    u = np.r_[backfill(w["flow"].mean(1)), base["v_lunar"].mean(1)]
    a, b = [
        np.clip(np.r_[backfill(w[t]), fit(w[t])], 1.0, 60000.0)
        for t in ("west", "east")
    ]
    x = truth["flow"].mean(1)
    w1, w2 = truth["west"], truth["east"]
    valid = np.isfinite(x + w1 + w2)
    stats = {
        "rows": int(valid.sum()),
        "flow_missing": int(sum(~np.isfinite(x))),
        "gradient_missing": int(sum(~np.isfinite(w1 + w2))),
    }
    trials = {
        tag: q for tag, q in base.items() if tag in ("v_lunar", "s_lunar", "s_mean")
    }
    for tag, activity, slope, reset in [
        ("causal", False, False, False),
        ("future_mean", True, False, False),
        ("future_ec", False, True, False),
        ("future_both", True, True, False),
        ("reset", True, True, True),
    ]:
        v, y, z = u.copy(), a.copy(), b.copy()
        if activity:
            v[N:] = np.where(np.isfinite(x), x, v[N:])
        if slope:
            avail = np.isfinite(w1 + w2)
            y[N:] = np.where(avail, w1, y[N:])
            z[N:] = np.where(avail, w2, z[N:])
        if reset:
            v[N:] = np.where(valid, v[N:], np.nan)
        flow, difference, _ = physical(w, k, v, y, z)
        if tag == "causal":
            np.testing.assert_allclose(base["v_column"], flow[N:], atol=1e-10)
            if "s_column" in base:
                np.testing.assert_allclose(base["s_column"], difference[N:], atol=1e-7)
        trials["v_" + tag] = flow[N:]
        if "s_column" in base:
            trials["s_" + tag] = difference[N:]
    truth["flow"][~valid] = np.nan
    truth["jump"][~valid] = np.nan
    # Keep every causal timestamp, but narrow checks to simultaneous support.
    result = assess(trials, truth, w)
    result["conditional_support"] = stats
    return result


if __name__ == "__main__":
    save("drivers", {"conditional": {k: run(k) for k in cases()}})
