"""Causal release disagreement flags. Never edit a measured input."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from gl_source import CFS, YEARS, blocks, delay, iso, openings, report, save, stamp


def windows(a, width):
    return sliding_window_view(np.r_[np.full(width - 1, np.nan), a], width)


def stale(series, width):
    x = windows(series, width)
    return np.ptp(x, axis=1) <= np.maximum(10 * CFS, 0.002 * np.mean(x, axis=1))


def predictions(a):
    u = a["total"]
    v = a["branch"]
    low = a["low"]
    r = a["outlet"]
    valid = np.isfinite(u + v)
    conflict = valid & (abs(v - u) > 0.1 * u)
    together = windows(conflict.astype(float), 3).sum(axis=1) == 3
    known = np.where(valid, u, np.nan)
    controls = {
        "total": known,
        "branches": np.where(valid, v, np.nan),
        "immediate": np.where(conflict, v, known),
        "persistent": np.where(together, v, known),
    }
    flags = {"over10": conflict, "sustained": together}
    for width in (3, 6, 12):
        old = stale(u - low, width)
        branch_stale = stale(r, width)
        appears_moved = abs(r - delay(r, width)) > 0.1 * np.maximum(
            CFS, abs(delay(r, width))
        )
        flagged = old & conflict & (appears_moved | together)
        flags[f"implicit_flat_{width}"] = old
        flags[f"weighted_{width}"] = flagged
        flags[f"branch_flat_{width}"] = branch_stale
        controls[f"flag_{width}"] = np.where(flagged, v, known)
    # The local reading at t can at most describe an earlier release.
    # Transport only the median source change since the three-hour lag.
    changes = 0.5 * ((u - delay(u, 3)) + (v - delay(v, 3)))
    estimate = a["flow"] + changes
    center = np.median(np.stack([known, v, estimate]), axis=0)
    controls["median"] = np.where(np.isfinite(center) & conflict, center, known)
    # Where the two sources disagree, bracket the step against the
    # last reported total. No substitution when there is no history.
    before = delay(known, 1)
    limit = np.maximum(10.0, 0.08 * before)
    controls["limited"] = np.where(
        conflict & np.isfinite(before),
        np.clip(v, before - limit, before + limit),
        known,
    )
    return controls, flags


def cases():
    ok = np.full(72, 125.0)
    step = ok.copy()
    step[36:] = 75.0

    def run(first, second):
        return predictions(
            {
                "total": first,
                "branch": second,
                "low": np.full(len(ok), 25.0),
                "outlet": second - 25.0,
                "flow": delay(second, 3),
            }
        )

    steady, flags = run(step, step)
    assert all(np.array_equal(s, step) for s in steady.values())
    assert not flags["weighted_6"].any()
    stays, s = run(ok, step)
    assert np.array_equal(stays["flag_6"], step)
    shifted, v = run(step, ok)
    # Both steady and stale become ambiguous if no release telemetry
    # changes for long enough. This is an expected counterexample.
    stop = ok.copy()
    stop[36:38] = 75.0
    burst, b = run(ok, stop)
    absent = ok.copy()
    absent[36:38] = np.nan
    missing, _ = run(absent, step)
    for r in missing.values():
        assert np.isnan(r[36:38]).all()
    return {
        "steady": True,
        "stale_total_detected": s["weighted_6"].sum(),
        "stale_branch_false": v["weighted_6"].sum(),
        "short_branch_false": b["weighted_6"].sum(),
        "short_controls": {k: report(x - ok) for k, x in burst.items()},
        "stale_branch_controls": {k: report(x - step) for k, x in shifted.items()},
    }


def compare(y, civil):
    t, a, *_ = openings(y, civil)
    choices, flags = predictions(a)
    # Verify exact prefix invariance before any downstream test.
    for i in range(167, len(t), 37):
        cut = {k: x[:i] for k, x in a.items()}
        previous, signals = predictions(cut)
        for k, x in previous.items():
            np.testing.assert_array_equal(x, choices[k][:i])
        for k, x in signals.items():
            np.testing.assert_array_equal(x, flags[k][:i])
    target = delay(a["flow"], -3)
    supported = t >= stamp(f"{y}-05-19")
    good = supported & np.isfinite(target + choices["total"])
    out = {}
    for key, mask in (
        ("eligible", good),
        ("conflict", good & flags["over10"]),
        ("detected", good & flags["weighted_6"]),
    ):
        out[key] = {name: report((v - target)[mask]) for name, v in choices.items()}
    out["counts"] = {k: m.sum() for k, m in flags.items()}
    out["detected_periods"] = [
        {"first": iso(t[i[0]]), "last": iso(t[i[-1]]), "n": len(i)}
        for i in blocks(t, flags["weighted_6"])
    ]
    out["missing_when_conflict"] = (flags["over10"] & ~good).sum()
    out["over10_change_by_lead"] = {}
    for h in (1, 2, 3, 4, 6, 8, 12):
        obs = delay(a["flow"], -h)
        mask = flags["over10"] & supported
        out["over10_change_by_lead"][h] = {
            k: report((choices[k] - obs)[mask]) for k in ("total", "branches", "flag_6")
        }
    return out


if __name__ == "__main__":
    save(
        "flags",
        {
            "synthetic": cases(),
            **{
                k: {y: compare(y, civil) for y in YEARS}
                for k, civil in (("fixed", False), ("civil", True))
            },
        },
    )
