"""Audit alternate causes of two flat but disagreeing release feeds."""

import numpy as np

from gl_flags import predictions, windows
from gl_source import YEARS, delay, openings, report, save, stamp


def audited(a):
    q, flags = predictions(a)
    v = q["branches"]
    u = q["total"]
    local = a["flow"]
    candidate = flags["weighted_6"]
    # Once both sensors have held for six hours, their age alone is
    # not evidence in favor of one. Require an earlier downstream check.
    aerr = abs(local - delay(u, 3))
    berr = abs(local - delay(v, 3))
    prior = (berr + 0.05 * local < aerr) & (berr <= 0.1 * local)
    confirmed = windows(prior.astype(float), 3).sum(axis=1) == 3
    # Alternative from the physical outlet over the prior operating day.
    outlet = a["outlet"]
    old = delay(outlet, 24)
    delta = outlet - old
    changes = np.diff(windows(outlet, 25), axis=1)
    # Allow meter rounding. Every substantive change in the same direction.
    coherent = (abs(delta) > 0.1 * old) & np.all(
        changes * np.sign(delta[:, None]) >= -1.0, axis=1
    )
    gates = {
        "local": candidate & confirmed,
        "moving": candidate & coherent,
        "single": candidate & ~flags["branch_flat_6"],
        "supported": candidate & (confirmed | (~flags["branch_flat_6"] & coherent)),
    }
    return q | {k: np.where(m, v, u) for k, m in gates.items()}, flags | gates


def synthetic():
    steady = np.full(96, 125.0)
    step = steady.copy()
    step[36:] = 75.0
    short = steady.copy()
    short[36:38] = 75.0
    cases = {
        "flat_total": (steady, step, step),
        "flat_branch": (step, steady, step),
        "gauge_optimistic": (step, steady, steady),
        "gauge_flat": (steady, step, steady),
        "branch_glitch": (steady, short, steady),
        "total_glitch": (short, steady, steady),
    }
    result = {}
    for k, (u, v, r) in cases.items():
        x = {
            "total": u,
            "branch": v,
            "low": np.full(len(u), 25.0),
            "outlet": v - 25.0,
            "flow": delay(r, 3),
        }
        q, flags = audited(x)
        true = u if k == "gauge_optimistic" else v if k == "gauge_flat" else r
        result[k] = {
            s: {"wrong_hours": (z != true).sum(), "rmse": report(z - true)["rmse"]}
            for s, z in q.items()
        }
        result[k]["counts"] = {
            s: f.sum()
            for s, f in flags.items()
            if s in ("supported", "moving", "local", "single")
        }
    return result


def field(y, civil):
    t, a, *_ = openings(y, civil)
    q, m = audited(a)
    for k in range(167, len(t), 97):
        cut = {n: v[:k] for n, v in a.items()}
        check, _ = audited(cut)
        for n, v in q.items():
            np.testing.assert_array_equal(v[:k], check[n])
    obs = delay(a["flow"], -3)
    mask = (t >= stamp(f"{y}-05-19")) & np.isfinite(obs)
    return {
        "counts": {n: b.sum() for n, b in m.items()},
        **{
            name: {n: report((v - obs)[mask & use]) for n, v in q.items()}
            for name, use in (("all", True), ("conflict", m["over10"]))
        },
    }


if __name__ == "__main__":
    save(
        "dispute",
        {
            "synthetic": synthetic(),
            **{
                k: {y: field(y, civil) for y in YEARS}
                for k, civil in (("fixed", False), ("civil", True))
            },
        },
    )
