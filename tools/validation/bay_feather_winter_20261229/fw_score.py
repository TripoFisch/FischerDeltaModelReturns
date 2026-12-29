"""One frozen set of common panels across unfamiliar operating seasons."""

import numpy as np
from gl_flags import predictions
from gl_forecast import score
from gl_source import DAY, H, delay, report
from gl_uncert import paired
from gridley_history import change

from fw_source import STARTS, arrays, check, put
from fw_wave import matrices

PREVIOUS = (
    "hold",
    "previous",
    "six_split",
    "increment_split",
    "late_low",
    "half_low",
    "smooth",
    "gate",
    "six_gate",
)
BASIC = ("hold", "previous", "smooth")
HYDRO = BASIC + ("triangle", "upper", "edges", "both")


def matched(v, k, truth):
    return np.isfinite(truth) & np.logical_and.reduce([np.isfinite(v[n]) for n in k])


def reduced(v, k):
    return {n: v[n] for n in k}


def compare(target, paths, k, start, base, period):
    data = reduced(paths, k)
    s = score(target, data, base)
    sensitivity = paired(target, data, np.arange(len(start)), period)
    return {"scores": s, "sensitivity": sensitivity}


def availability(t, start, leads, common, base, target, daily):
    hours = t[start, None] + H * leads
    dates = (hours - 8 * H - 1) // DAY
    changed = common & (change(base, target) != 0)
    return {
        "possible": common.size,
        "covered": common.sum(),
        "unique_times": len(np.unique(hours[common])),
        "unique_days": len(np.unique(dates[common])),
        "issuances": common.any(axis=1).sum(),
        "supported_change_weeks": len(
            np.unique(np.flatnonzero(changed.any(axis=1)) // (7 if daily else 168))
        ),
        "change_pairs": changed.sum(),
        "missing_target": (~np.isfinite(target)).sum(),
    }


def signals(t, x, q):
    first = t[0] + 7 * DAY - H
    ok = t >= first
    v, flags = predictions(x)
    result = {}
    for k in ("total", "branch", "flag_6"):
        source = v["branches" if k == "branch" else k]
        err = delay(source, 3) - x["flow"]
        result[k] = {
            "all": report(err[ok]),
            "changes": report((err - delay(err, 3))[ok]),
            "conflict": report(
                err[ok & delay(flags["over10"].astype(float), 3).astype(bool)]
            ),
        }
    qshift = x["flow"] - delay(x["flow"], 1)
    hshift = x["stage"] - delay(x["stage"], 1)
    supported = ok & np.isfinite(qshift + hshift)
    result["observed"] = {
        "pairs": supported.sum(),
        "opposite": (supported & (qshift * hshift < 0)).sum(),
        "large_steps": (supported & (abs(hshift) > 0.3 * 0.3048)).sum(),
        "flagged": (ok & (q["flow"] | q["stage"])).sum(),
        "over10": (ok & flags["over10"]).sum(),
        "weighted_6": (ok & flags["weighted_6"]).sum(),
        "old_rating_beyond_max": (ok & (x["flow"] > 3313.071051264)).sum(),
    }
    return result


def triggers(a, i, yes, base, pred, ts):
    x = a["low"][i]
    r = a["total"][i]
    old = a["low"][i - 6]
    before = a["total"][i - 6]
    low = change(old, x)
    full = change(before, r)
    known = np.isfinite(x + r + old + before)
    common = matched(pred, BASIC, yes)
    groups = {
        "low_only": known & (low != 0) & (full == 0),
        "total_only": known & (low == 0) & (full != 0),
        "both": known & (low == full) & (low != 0),
        "opposed": known & (low * full < 0),
        "quiet": known & (low == 0) & (full == 0),
        "missing": ~known,
    }
    assert np.all(sum(m.astype(int) for m in groups.values()) == 1)
    result = {}
    for k, cond in groups.items():
        use = common & cond[:, None]
        idx = np.flatnonzero(use.any(axis=1))
        runs = (
            np.split(idx, np.flatnonzero(np.diff(ts[idx]) > 6 * H) + 1)
            if len(idx)
            else []
        )
        e = np.where(
            common, (pred["smooth"] - yes) ** 2 - (pred["previous"] - yes) ** 2, 0.0
        )
        delta = e.sum()
        drops = [float(delta - e[run].sum()) for run in runs]
        result[k] = {
            "runs": len(runs),
            "starts": len(idx),
            "weeks": len(np.unique(idx // 168)),
            "total_sse_change": delta,
            "after_removing_run": [min(drops), max(drops)] if drops else None,
            "scores": score(yes, reduced(pred, BASIC), base, use),
        }
    return result


def trials(t, a, flags, age, daily):
    ready = t >= t[0] + 7 * DAY - H
    if daily:
        ready &= (t % DAY == 8 * H) & (t <= t[-1] - 336 * H)
    start = np.flatnonzero(ready)
    i = start - age
    leads = np.arange(1, 337) if daily else np.array([1, 2, 3, 4, 5, 6, 12])
    paths, base, staleness, stats, strict = matrices(a, i, age, leads)
    for j in np.linspace(0, len(i) - 1, 5, dtype=int):
        truncated = {k: v[: i[j] + 1] for k, v in a.items()}
        got, *_ = matrices(truncated, i[j : j + 1], age, leads)
        for k, x in paths.items():
            np.testing.assert_array_equal(x[j], got[k][0])
    target = np.pad(a["flow"], (0, int(leads.max())), constant_values=np.nan)[
        start[:, None] + leads
    ]
    intervals = (
        {"all": leads <= 336, "day14": leads > 312}
        if daily
        else {"six": leads <= 6, "twelve": leads == 12}
    )
    result = {"kinematics": stats}
    for k, use in intervals.items():
        obs = target[:, use]
        sub = {name: w[:, use] for name, w in paths.items()}
        area = matched(sub, PREVIOUS, obs)
        b = 14 if daily else 168
        notes = availability(t, start, leads[use], area, base, obs, daily)
        full = compare(obs, sub, PREVIOUS, start, base, b)
        minimal = compare(obs, sub, BASIC, start, base, b)
        hydro = compare(obs, sub, HYDRO, start, base, b)
        notes["minimal"] = availability(
            t, start, leads[use], matched(sub, BASIC, obs), base, obs, daily
        )
        future = start[:, None] + leads[use]
        flagged = np.pad(flags["flow"], (0, 336))[future]
        event = np.isfinite(a["flow"]) & ~np.isfinite(delay(a["flow"], 1))
        recent = np.convolve(event.astype(int), np.ones(6, dtype=int))[: len(event)] > 0
        other = {
            "stale": (staleness > 6)[:, None],
            "flagged": flagged,
            "after_gap": np.pad(recent, (0, 336))[future],
            "high": base > 200.0,
            "negative": base < 0.0,
        }
        if not daily:
            other["where_supported"] = strict[:, None]
        out = {
            "support": notes,
            "original": full,
            "minimal": minimal,
            "waves": hydro,
            "tags": {
                tag: score(
                    obs,
                    reduced(sub, HYDRO if tag == "where_supported" else BASIC),
                    base,
                    mask,
                )
                for tag, mask in other.items()
            },
        }
        if k == "six":
            out["triggers"] = triggers(a, i, obs, base, sub, t[start])
        result[k] = out
    return result


def suite(panel, civil):
    t, a, q, support = arrays(panel, civil)
    out = {"support": support, "diagnoses": signals(t, a, q)}
    for age in (1, 2):
        out[str(age)] = {
            "roll": trials(t, a, q, age, False),
            "daily": trials(t, a, q, age, True),
        }
    return out


if __name__ == "__main__":
    check()
    for p in STARTS:
        result = {"fixed": suite(p, False)}
        if p.startswith("summer"):
            result["civil"] = suite(p, True)
        put(p, result)
