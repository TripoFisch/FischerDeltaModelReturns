"""Historical fortnight-ahead projection with no future observations as drivers."""

import numpy as np

from observation import check, finish
from observed import M2, finite
from windows import campaigns, clock_summary, local, pair, rms, score, usable

NAMES = ("common", "historical", "local", "independent", "last")
OMEGA = 2 * np.pi / np.array([M2, 12 * 60, 23.93447 * 60, 25.81934 * 60, M2 / 2])


def harmonic(z):
    w = z[:, None] * OMEGA
    return np.column_stack([np.ones(len(z)), np.cos(w), np.sin(w)]), np.column_stack(
        [np.zeros(len(z)), -OMEGA * np.sin(w), OMEGA * np.cos(w)]
    )


def predict(t, x, target):
    """Only first-fortnight velocities and target times enter this function."""
    ok = finite(x)
    origin = t[0]
    assert t[-1] < target[0] and ok.mean() >= 0.8
    mat, _ = harmonic(t - origin)
    params, _, rank, _ = np.linalg.lstsq(mat[ok], x[ok], rcond=None)
    assert rank == mat.shape[1]
    h, dh = harmonic(target - origin)
    both = h @ params
    co = np.linalg.lstsq(mat[ok], x[ok].mean(1), rcond=None)[0]
    u = h @ co
    du = dh @ co
    assert abs(both.mean(1) - u).max() < 1e-12
    coeff = local(t, x)
    beta = 10
    terms = {
        "common": pair(u, 0),
        "historical": pair(u, du * np.tan(2 * np.pi * beta / M2) * M2 / (2 * np.pi)),
        "local": pair(u, coeff[0] * u + coeff[1] * du + coeff[2]),
        "independent": both,
        "last": np.tile(x[ok][-1], (len(target), 1)),
    }
    # Map each future time to the latest prelaunch point one or more
    # two-M2 periods earlier. Do not use a newly measured target value.
    period = 2 * M2
    at = target - np.ceil((target - t[-1]) / period) * period
    i = np.clip(np.searchsorted(t, at), 1, len(t) - 1)
    j = np.where(abs(t[i - 1] - at) < abs(t[i] - at), i - 1, i)
    assert (t[j] < target[0]).all()
    info = {
        "rank": rank,
        "condition_number": np.linalg.cond(mat[ok]),
        "last_observation_before_launch_min": target[0] - t[ok][-1],
        "local": coeff.tolist(),
        "recurrence_max_clock_error_min": abs(t[j] - at).max(),
    }
    return terms, u, x[j], info


def run(q):
    t, x = q["fit"]
    target, actual = q["test"]
    terms, mean, rec, info = predict(t, x, target)
    ok = finite(actual)
    for a in terms.values():
        a[~ok] = np.nan
    result = score(target, actual, terms, "common", mean)
    days = []
    for day in range(14):
        ii = ok & ((target - target[0]) // 1440 == day)
        daily = {"day": day + 1, "n": ii.sum(), "rmse_m_s": {}}
        if ii.any():
            daily["rmse_m_s"] = {k: rms(a[ii] - actual[ii]) for k, a in terms.items()}
        days.append(daily)
    support = ok & finite(rec)
    same = {"recurrence": rec, **terms}
    repeat = (
        {k: rms(a[support] - actual[support]) for k, a in same.items()}
        if support.any()
        else {}
    )
    result.update(
        daily=days,
        design=info,
        recurrence_supported=support.sum(),
        matched_recurrence_rmse_m_s=repeat,
    )
    return result


if __name__ == "__main__":
    check("outlook")
    results = {}
    for k, q in campaigns():
        result = clock_summary(q)
        if usable(q):
            result["score"] = run(q)
        results[k] = result
    finish("outlook", sites=results)
