"""Measured target and timing diagnostics, excluded from prediction."""

import numpy as np
from az_records import hourly
from rr_data import mean

from rx_schedule import DAY, aim, marks


def release(y, raw, z, estimates):
    issue = raw[0]
    t, obs, flags, _ = hourly(y, raw[2])
    ix = np.searchsorted(t, z["dates"])
    np.testing.assert_array_equal(t[ix], z["dates"])
    actual = mean(obs["ORF25"][ix])
    complete = np.isfinite(obs["ORF25"][ix]).all(-1) & ~flags["ORF25"][ix].any(-1)
    limits = aim(y, issue)

    def transition(date):
        return (issue <= date) & (date < issue + 14 * DAY)

    change = limits[:, 0] != limits[:, -1]
    mask = np.isfinite(actual) & np.isfinite(np.stack(list(estimates.values()))).all(0)
    groups = {
        "all": mask,
        "september": mask & transition(marks(y)[1])[:, None],
        "changes": mask & change[:, None],
        "other": mask & (~change)[:, None],
        "clean": mask & complete,
    }
    results = {}
    for key, use in groups.items():
        rows = {}
        for name, v in estimates.items():
            error = v - actual
            row = {}
            for block, subset in (("all", use), ("day14", use & (np.arange(14) == 13))):
                w = error[subset]
                row[block] = {
                    "n": len(w),
                    "dates": len(np.unique(z["dates"][subset])),
                    "rmse": np.sqrt(np.mean(w * w)) if len(w) else None,
                    "bias": w.mean() if len(w) else None,
                }
            rows[name] = row
        results[key] = rows
    return results


def timings(y, raw, clock, clean):
    t, obs, flags, _ = hourly(y, raw[2], clock)
    centre = marks(y)[1] + DAY
    results = {}
    for key in ("ORF25", "FRA25"):
        v = obs[key]
        ok = np.isfinite(v).all(-1)
        if clean:
            ok &= ~flags[key].any(-1)
        means = v.mean(-1)
        candidates = []
        for n in range(-10, 11):
            j = np.searchsorted(t, centre + n * DAY)
            assert t[j] == centre + n * DAY
            block = slice(j - 3, j + 3)
            if not ok[block].all():
                continue
            before, after = means[block].reshape(2, 3).mean(1)
            candidates.append(
                {
                    "offset": n,
                    "before": before,
                    "after": after,
                    "change": after - before,
                }
            )
        results[key] = {
            "count": len(candidates),
            "first_min": min(candidates, key=lambda a: a["change"])
            if candidates
            else None,
            "boundary": next((d for d in candidates if d["offset"] == 0), None),
            "tested": candidates,
        }
    return results
