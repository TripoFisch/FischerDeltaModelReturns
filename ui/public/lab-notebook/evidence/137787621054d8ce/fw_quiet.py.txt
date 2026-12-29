"""Post-test diagnostics of denied changes, false switches and a disputed zero."""

import numpy as np
from gl_flags import windows
from gl_forecast import score
from gl_source import CFS, YEARS, blocks, delay, iso, openings, report, stamp
from gl_uncert import options
from gridley_history import change
from gridley_release import carry

from fw_source import STARTS, arrays, check, put

HOURS = np.arange(1, 7)


def dispute(a):
    u = a["total"]
    low = a["low"]
    branch = a["branch"]
    conflict = (u == 0) & (low > 0) & (a["outlet"] > 0)
    return conflict, np.where(conflict, branch, u), np.where(conflict, np.nan, u)


def run(q, age, i):
    paths, b, old = options(q, i, age, HOURS)
    k = i + age - old
    base = {n: paths[n] for n in ("previous", "smooth", "hold")}
    t = q["total"]
    loc = q["low"]
    bad, zero, last = dispute(q)
    event = np.arange(len(t))

    def past(r, lag):
        before = np.where(k >= lag, r[k - lag], np.nan)
        after = r[i[:, None] + np.minimum(0, HOURS + age - lag)]
        return after - before[:, None]

    adjust = sum(past(loc, h) for h in (3, 4, 5, 6)) * 0.25 - past(loc, 3)

    def calc(u):
        return np.maximum(b + adjust + past(carry(u), 3), 0.0)

    base["contradicted"] = calc(zero)
    base["last_confirmed"] = calc(last)
    # If either endpoint or an intervening release is unsupported,
    # stay local until the disputed interval has passed.
    active = np.maximum.accumulate(np.where(bad | ~np.isfinite(t), event, -1))
    reason = active[i] >= k - 3
    base["unknown"] = np.where(reason[:, None], b, base["smooth"])
    wide = abs(t - q["branch"]) > 0.1 * t
    base["bracket"] = calc(np.where(wide, q["branch"], t))
    # Estimate the signal size only from the pre-issue channels.
    step = base["contradicted"] - b
    state = change(b, base["contradicted"]) != 0
    gate = state.any(axis=1)
    base["events"] = np.where(gate[:, None], base["contradicted"], b)
    # Median absolute deviation scaled to a nominal two-sigma band.
    hist = windows(carry(zero), 25)[i]
    d = np.diff(hist, axis=1)
    noise = 2 * 1.4826 * np.median(abs(d - np.median(d, axis=1)[:, None]), axis=1)
    dynamics = np.where(np.max(abs(step), axis=1) > noise, True, False)
    base["noise"] = np.where(dynamics[:, None], base["contradicted"], b)
    branch = (change(loc[i - 6], loc[i]) != 0) | (
        change(q["outlet"][i - 6], q["outlet"][i]) != 0
    )
    base["dual"] = np.where((gate | branch)[:, None], base["contradicted"], b)
    return base, b


def examples():
    a = np.full(96, 90.0)
    shut = a.copy()
    shut[36:48] = 0.0
    off = np.zeros(96)
    blank = a.copy()
    blank[36:48] = np.nan
    rows = {}
    for name, total, low, fast, true in (
        ("real_zero", shut, shut / 3, 2.0 * shut / 3, shut),
        ("bad_total", shut, a / 3, 2.0 * a / 3, a),
        ("bad_outlets", shut, a / 3, 2.0 * a / 3, shut),
        ("only_low", shut, a / 3, off, shut),
        ("missing", blank, a / 3, 2.0 * a / 3, a),
        ("delay", shut, delay(shut / 3, 3), delay(2.0 * shut / 3, 3), shut),
    ):
        mark, u, _ = dispute(
            {"total": total, "low": low, "outlet": fast, "branch": low + fast}
        )
        rows[name] = {
            "flags": mark.sum(),
            "raw": report(total - true),
            "alternative": report(u - true),
        }
    return rows


def suite(t, a, q, start, age):
    i = np.flatnonzero(t >= start) - age
    actual = np.pad(a["flow"], (0, 6), constant_values=np.nan)[i[:, None] + age + HOURS]
    p, b = run(a, age, i)
    for j in np.linspace(0, len(i) - 1, 5, dtype=int):
        earlier = {k: v[: i[j] + 1] for k, v in a.items()}
        first, _ = run(earlier, age, i[j : j + 1])
        for k, x in p.items():
            np.testing.assert_array_equal(first[k][0], x[j])
    original, _, _ = options(a, i, age, HOURS)
    panel = np.logical_and.reduce([np.isfinite(v) for v in original.values()])
    conflict, u, _ = dispute(a)
    details = []
    for ids in blocks(t, conflict & (t >= start)):
        info = {"from": iso(t[ids[0]]), "to": iso(t[ids[-1]]), "count": len(ids)}
        for key in ("total", "low", "branch", "outlet", "flow"):
            good = np.isfinite(a[key][ids])
            if not good.any():
                continue
            data = a[key][ids[good]] / CFS
            info[key] = {
                "min_cfs": data.min(),
                "max_cfs": data.max(),
                "flagged": q[key][ids].sum() if key in q else None,
            }
        target = delay(a["flow"], -3)
        info["lag3"] = {
            k: report((v - target)[ids])
            for k, v in (("reported", a["total"]), ("both_positive", u))
        }
        details.append(info)
    return {
        "paired": score(actual, p, b, panel),
        "broader": score(actual, p, b),
        "disputes": details,
    }


def all_seasons():
    result = {}
    for panel in [*STARTS, *[f"summer-{y}" for y in YEARS]]:
        for civil in (False, True) if panel.startswith("summer") else (False,):
            if panel in STARTS:
                t, a, q, _ = arrays(panel, civil)
                start = t[167]
            else:
                y = int(panel[-4:])
                t, a, q, *_ = openings(y, civil)
                start = stamp(f"{y}-05-19")
            result[panel + ("-civil" if civil else "-fixed")] = {
                age: suite(t, a, q, start, age) for age in (1, 2)
            }
    return result


if __name__ == "__main__":
    check()
    put("zero", examples())
    put("quiet", all_seasons())
