"""Can an additive stage difference explain the post-gap flow discrepancy?"""

import numpy as np

from gl_source import (
    CFS,
    DAY,
    YEARS,
    H,
    blocks,
    delay,
    iso,
    openings,
    report,
    save,
    stamp,
    utc,
)

FOOT = 0.3048
AFTER = utc("2026-06-10T20:00")
STEP = utc("2026-06-24T17:15")


def level_curve(records):
    # A descriptive rating reference, without extrapolation. The flow was
    # computed from this gauge, so this cannot establish an independent truth.
    q = np.concatenate([data["flow"] for data in records])
    h = np.concatenate([data["stage"] for data in records])
    valid = np.isfinite(q + h)
    x = q[valid]
    y = h[valid]
    knots = np.unique(x)
    top = np.array([np.median(y[x == a]) for a in knots])
    stage = np.unique(y)
    flow = np.array([np.median(x[y == a]) for a in stage])

    def height(a):
        return np.interp(a, knots, top, left=np.nan, right=np.nan)

    def flowrate(a):
        return np.interp(a, stage, flow, left=np.nan, right=np.nan)

    return (
        height,
        flowrate,
        {
            "n": valid.sum(),
            "min_max": [knots[0], knots[-1]],
            "knots": len(knots),
            "stage_knots": len(stage),
            "q_negative_slopes": (np.diff(flow) < 0).sum(),
            "h_negative_slopes": (np.diff(top) < 0).sum(),
        },
    )


def evidence(y, clock, z, rating):
    t, a, q, ts, x, _, _ = z
    level, discharge, _ = rating
    ok = (t >= stamp(f"{y}-05-19")) & np.isfinite(a["flow"] + a["stage"])
    rate = x["flow"] - discharge(x["stage"])
    velocity = x["flow"] - delay(x["flow"], 4)
    h_delta = x["stage"] - level(x["flow"])
    threshold = 10.0
    output = {
        "rating_h": report(h_delta),
        "rating_q": report(rate),
        "rise": report(h_delta[velocity > threshold]),
        "fall": report(h_delta[velocity < -threshold]),
        "quiet": report(h_delta[abs(velocity) <= threshold]),
        "flagged_together": (ok & (q["flow"] | q["stage"])).sum(),
    }
    gaps = blocks(t, (t >= stamp(f"{y}-05-19")) & ~np.isfinite(a["flow"]))
    output["gaps"] = [
        {"start": iso(t[b[0]]), "last": iso(t[b[-1]]), "n": len(b)}
        for b in gaps
        if len(b) >= 3
    ]
    rawsteps = {}
    for k in ("stage", "flow", "below", "total", "branch"):
        v = a[k]
        shifts = np.diff(v)
        flat = (np.diff(v) == 0) & np.isfinite(v[1:] + v[:-1])
        runs = blocks(t[1:], flat)
        best = max(runs, key=len)
        rawsteps[k] = {
            "longest_equal_h": len(best) + 1,
            "first": iso(t[best[0]]),
            "last": iso(t[best[-1] + 1]),
            "level": v[best[0]],
            "change_p01_p50_p99": np.nanquantile(shifts, [0.01, 0.5, 0.99]).tolist(),
        }
    output["runs"] = rawsteps
    j = np.nanargmax(abs(np.diff(x["stage"]))) + 1
    shock = {
        "start": iso(ts[j - 1]),
        "end": iso(ts[j]),
        "raw_15min": [[x["stage"][k] / FOOT, x["flow"][k] / CFS] for k in (j - 1, j)],
    }
    for key in ("total", "branch", "below"):
        samples = a[key][abs(t - ts[j]) <= 6 * H]
        if np.isfinite(samples).any():
            shock[key + "_range"] = np.nanquantile(samples, [0.0, 0.5, 1.0]).tolist()
    output["largest_jump"] = shock
    if y != 2026:
        return output
    after = AFTER - int(clock) * H
    step = STEP - int(clock) * H
    # Retain every large measured jump, including start-up.
    changes = np.diff(x["stage"])
    shock_indices = np.flatnonzero(abs(changes) > 0.3 * FOOT) + 1
    output["large"] = [
        {
            "when": iso(ts[i]),
            "level_m": [x["stage"][i - 1], x["stage"][i]],
            "discharge_m3s": [x["flow"][i - 1], x["flow"][i]],
            "both_unflagged": not any(
                z[5][k][i - 1 : i + 1].any() for k in ("flow", "stage")
            ),
            "before_gap": not np.isfinite(x["stage"][i - 2]),
        }
        for i in shock_indices
    ]
    assert step in ts[shock_indices]
    sections = {
        "before": (t >= after - 20 * DAY) & (t < after),
        "learn": (t >= after) & (t < after + DAY),
        "between": (t >= after + DAY) & (t < step),
        "following": (t >= step) & (t < step + 4 * DAY),
        "late": t >= step + 4 * DAY,
    }
    output["release_models"] = {}
    for name in ("total", "branch"):
        for h in (1, 3, 6):
            source = delay(a[name], h)
            in_range = ok & np.isfinite(source + level(source))
            cal = in_range & sections["learn"]
            assert cal.sum() >= 12
            h_offset = np.median(a["stage"][cal] - level(source[cal]))
            q_offset = np.median(a["flow"][cal] - source[cal])
            alternatives = {
                "reported": a["flow"],
                "minus_flow": a["flow"] - q_offset,
                "minus_stage": discharge(a["stage"] - h_offset),
                "minus_one_foot": discharge(a["stage"] - FOOT),
            }
            rows = {}
            for key, keep in sections.items():
                use = in_range & keep
                match = use & np.isfinite(sum(alternatives.values()))
                delta = a["stage"] - level(source)
                variations = {}
                for change in (0.9, 1.0, 1.1):
                    alternate = a["stage"] - level(source * change)
                    eligible = np.isfinite(alternate) & use
                    variations[str(change)] = {
                        "n": eligible.sum(),
                        "median_m": np.median(alternate[eligible])
                        if eligible.any()
                        else None,
                    }
                rows[key] = {
                    "hour_count": use.sum(),
                    "stage_error_m": report(delta[use]),
                    "sensitivity": variations,
                    "discharge_m3s": {
                        label: report((pred - source)[match])
                        for label, pred in alternatives.items()
                    },
                    "change_over_3h": report(
                        (a["flow"] - delay(a["flow"], 3) - source + delay(source, 3))[
                            use
                        ]
                    ),
                }
            output["release_models"][name + str(h)] = {
                "stage_offset": h_offset,
                "flow_offset": q_offset,
                "periods": rows,
            }
    return output


def audit():
    output = {}
    for civil in (False, True):
        z = {y: openings(y, civil) for y in YEARS}
        rating = level_curve([z[yr][4] for yr in (2023, 2024)])
        data = {"reference": rating[2]}
        for y in YEARS:
            data[str(y)] = evidence(y, civil, z[y], rating)
        output["civil" if civil else "fixed"] = data
    save("stage", output)


if __name__ == "__main__":
    audit()
