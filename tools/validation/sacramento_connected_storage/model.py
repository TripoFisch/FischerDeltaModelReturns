"""Conditional storage arithmetic and independent stage-shape diagnostics."""

import numpy as np


def storage_change(area_m2, stage_change_m, fraction):
    if (
        not np.isfinite([area_m2, stage_change_m, fraction]).all()
        or area_m2 < 0
        or not 0 <= fraction <= 1
    ):
        raise ValueError(
            "Finite nonnegative area, finite change and fraction in[0,1] required"
        )
    return float(area_m2 * stage_change_m * fraction)


def scenarios(area, delta, fractions, mainstem, seconds):
    if not np.isfinite(seconds) or seconds <= 0:
        raise ValueError("Positive covered duration required")
    rows = []
    for fraction in fractions:
        change = storage_change(area, delta, fraction)
        cases = {}
        for name, previous in mainstem.items():
            base = previous["unresolved_residual_m3"]["wilkins_verona"]
            lower = previous["unresolved_residual_m3"]["verona_freeport"]
            remainder = base - change
            cases[name] = {
                "upper_residual_m3": remainder,
                "upper_residual_mean_m3s": remainder / seconds,
                "absolute_residual_reduction_m3s": (abs(base) - abs(remainder))
                / seconds,
                "whole_residual_m3": remainder + lower,
                "lower_residual_unchanged_m3": lower,
            }
        rows.append(
            {
                "fraction": fraction,
                "conditional_area_m2": fraction * area,
                "storage_change_m3": change,
                "mainstem_cases": cases,
            }
        )
    return rows


def coherence(intervals, a, b):
    intervals = np.asarray(intervals, float).reshape(-1, 2)
    a, b = np.asarray(a, float), np.asarray(b, float)
    if (
        a.shape != intervals.shape
        or b.shape != intervals.shape
        or not np.isfinite(np.r_[a.ravel(), b.ravel()]).all()
    ):
        raise ValueError(
            "Paired finite endpoint arrays on identical intervals required"
        )
    dt = np.diff(intervals, axis=1).ravel()
    if not len(dt):
        return {"covered_hours": 0.0, "increments": 0}
    if (dt <= 0).any() or (intervals[1:, 0] < intervals[:-1, 1]).any():
        raise ValueError("Ordered positive disjoint intervals required")
    da, db = np.diff(a, axis=1).ravel(), np.diff(b, axis=1).ravel()
    rate_a, rate_b = da / dt, db / dt
    correlation = (
        float(np.corrcoef(rate_a, rate_b)[0, 1])
        if rate_a.std() > 0 and rate_b.std() > 0
        else None
    )
    active = (abs(da) > 1e-12) | (abs(db) > 1e-12)
    return {
        "covered_hours": float(dt.sum() / 3600),
        "increments": len(dt),
        "signed_stage_change_a_m": float(da.sum()),
        "signed_stage_change_b_m": float(db.sum()),
        "cumulative_change_difference_m": float((da - db).sum()),
        "maximum_absolute_cumulative_difference_m": float(
            abs(np.cumsum(da - db)).max()
        ),
        "same_direction_fraction_all": float(np.mean(np.sign(da) == np.sign(db))),
        "same_direction_fraction_when_either_changes": float(
            np.mean(np.sign(da[active]) == np.sign(db[active]))
        )
        if active.any()
        else None,
        "increment_rate_correlation": correlation,
        "absolute_increment_difference_m": float(abs(da - db).sum()),
        "meaning": "Constant gauge offsets cancel; these are temporal differences, not an absolute hydraulic gradient or measured inter-gauge flow.",
    }
