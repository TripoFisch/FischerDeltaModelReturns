"""Sources stop at the last eligible hour. Evaluation runs on the raw downstream meter."""

from unittest.mock import patch

import gridley_issued as issued
import numpy as np
from gridley_metrics import event
from gridley_release import carry

from gl_assess import audited
from gl_motion import fronts
from gl_source import CACHE, YEARS, H, iso, openings, report, save, stamp


def line(a, i, age, leads):
    # Causal carry of missing observations only within available history.
    # Use the same late reading for hold and the old three-hour control.
    q, _ = audited(a)
    n = len(a["flow"])
    idx = np.maximum.accumulate(np.where(np.isfinite(a["flow"]), np.arange(n), -1))[i]
    latest = np.where(idx >= 0, a["flow"][idx], np.nan)[:, None]
    age_q = i + age - idx
    step = age + np.array(leads)

    def transfer(r, lag, allow_fill=True):
        dat = carry(r) if allow_fill else r
        v = dat[i[:, None] + np.minimum(0, step - lag)]
        prev = np.where(idx >= lag, dat[idx - lag], np.nan)
        return v, prev[:, None]

    release, old = transfer(a["total"], 3)
    out = {
        "hold": np.broadcast_to(latest, release.shape),
        "total": release,
        "previous": np.maximum(0.0, release - old + latest),
    }
    # No invisible branch infilling. Restrict support when a report is missing.
    for key in ("branches", "flag_6", "supported", "median", "limited"):
        x, prior = transfer(q[key], 3, False)
        out[key] = x
        if key in ("branches", "supported"):
            out["increment_" + key] = np.maximum(0.0, latest + x - prior)
    outlet, out_prior = transfer(a["outlet"], 3, False)
    branch, b_prior = transfer(a["low"], 6, False)
    out["split"] = outlet + branch
    offset = latest - out_prior - b_prior
    out["increment_split"] = np.maximum(0.0, out["split"] + offset)
    out["fade_split"] = np.maximum(
        0.0, out["split"] + offset * np.exp(-(age_q[:, None] + leads) / 24.0)
    )
    # If the local reading is too old to initialize a correction, keep
    # the upstream estimate as a distinct fallback with its own score.
    out["six_split"] = np.where(
        (idx >= 0)[:, None] & (age_q <= 6)[:, None],
        out["increment_split"],
        out["split"],
    )
    # Most recent 24 hours of initial state. Use the final step after 24 h.
    smooth = fronts(q["supported"], hours=np.arange(25))
    out["front"] = smooth[i[:, None], np.minimum(step, 24)]
    return out, latest, age_q


def checks(a, i, age, leads, paths):
    # A subsequent sample must never alter an earlier prediction.
    for j in np.linspace(0, len(i) - 1, 5, dtype=int):
        old = {k: v[: i[j] + 1] for k, v in a.items()}
        alt, _, _ = line(old, i[j : j + 1], age, leads)
        for k, x in paths.items():
            np.testing.assert_array_equal(x[j], alt[k][0])


def score(actual, out, base, mask=True):
    ok = np.isfinite(actual) & mask
    for x in out.values():
        ok &= np.isfinite(x)
    return {
        k: report((x - actual)[ok])
        | {"change": event(np.where(ok, actual, np.nan), x, base)}
        for k, x in out.items()
    }


def rolling(y, a, t, age):
    leads = np.array([1, 2, 3, 4, 5, 6, 12])
    start = np.flatnonzero(t >= stamp(f"{y}-05-19"))
    i = start - age
    paths, base, ages = line(a, i, age, leads)
    checks(a, i, age, leads, paths)
    actual = np.pad(a["flow"], (0, int(leads.max())), constant_values=np.nan)[
        start[:, None] + leads
    ]
    out = {
        "starts": len(i),
        "stale": (ages > 6).sum(),
        "unknown": (~np.isfinite(base)).sum(),
    }
    for k, cond in (
        ("six", leads <= 6),
        ("twelve", leads == 12),
        ("stale_six", (leads <= 6) & (ages > 6)[:, None]),
        ("fresh_six", (leads <= 6) & (ages <= 6)[:, None]),
    ):
        out[k] = score(actual, paths, base, cond)
    names = ("hold", "previous", "total", "split", "six_split")
    out["broader"] = score(actual, {k: paths[k] for k in names}, base, leads <= 6)
    out["available"] = {
        k: report((p - actual)[:, leads <= 6]) for k, p in paths.items()
    }
    return out


def byday(y, a, t, age):
    start = np.flatnonzero(
        (t >= stamp(f"{y}-05-19")) & (t % 86400 == 8 * H) & (t <= t[-1] - 336 * H)
    )
    leads = np.arange(1, 337)
    pred, base, ages = line(a, start - age, age, leads)
    target = a["flow"][start[:, None] + leads]
    result = {"starts": len(start), "stale": (ages > 6).sum()}
    for tag, mask in (
        ("all", True),
        ("day1", leads <= 24),
        ("week2", leads > 168),
        ("day14", leads > 312),
    ):
        result[tag] = score(target, pred, base, mask)
    result["days"] = {
        k: [report((p - target)[:, j : j + 24]) for j in range(0, 336, 24)]
        for k, p in pred.items()
    }
    return result


def agency(y, a, t):
    group = str(y)
    result = {}
    for day in issued.DATES[group]:
        issue = issued.time0(day)
        launch = np.flatnonzero(t == issue)
        if not len(launch):
            result[day] = {"reason": "outside the new release archive"}
            continue
        assert int(launch[0]) + 336 < len(t)
        target = a["flow"][launch[:, None] + np.arange(1, 337)]
        case = {}
        for kind in ("det", "ensemble"):
            with patch.object(issued, "CACHE", CACHE["GRCACHE"]):
                z, meta = issued.decode(group, day, kind)
            if "GRIC1" not in z:
                case[kind] = {"reason": "station or issue unavailable"}
                continue
            mean = np.mean(z["GRIC1"], axis=1)
            stops = np.flatnonzero(~np.isfinite(mean))
            if len(stops):
                mean[stops[0] :] = np.nan
            assert meta["launch"] == issue and meta["issue"] == issue - 20 * H
            for age in (1, 21):
                # The archived ensemble begins at the 08 UTC comparison
                # time, already 20 h into the nominal issue.
                p, base, ages = line(a, launch - age, age, np.arange(1, 337))
                names = (
                    "hold",
                    "previous",
                    "total",
                    "supported",
                    "increment_split",
                    "six_split",
                    "split",
                )
                pred = {k: p[k] for k in names}
                pred["GRIC1"] = mean[1:][None, :]
                case[f"{kind}_{age}"] = {
                    "last_allowed": iso(issue - age * H),
                    "gauge_age_h": ages[0],
                    "agency_support": report((mean[1:] - target)[:, :316]),
                    "matched": score(target, pred, base, np.arange(336) < 316),
                    "after336": score(target, pred, base, np.arange(336) >= 316),
                }
        result[day] = case
    return result


def run(y, civil):
    t, a, *_ = openings(y, civil)
    return {
        "short": {age: rolling(y, a, t, age) for age in (1, 2)},
        "long": {age: byday(y, a, t, age) for age in (1, 2)},
        "agency": agency(y, a, t),
    }


if __name__ == "__main__":
    for y in YEARS:
        save(
            f"forecast-{y}",
            {k: run(y, c) for k, c in (("fixed", False), ("civil", True))},
        )
