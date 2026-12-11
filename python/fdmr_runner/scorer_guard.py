"""Zero-fallback, sign-preserving field-observation scoring primitives.

Enforces three non-negotiable rules for public and release scorecards:
1. Disconnected or missing observations (`n_pairs < min_pairs`) return
   `n_pairs = 0` (or actual pair count), `score = None`, `signed_corr = None`,
   and `verdict = None` — never a fallback literal or prior-release constant.
2. Correlation (`signed_corr`) strictly preserves its algebraic sign in
   `[-1.0, +1.0]` — never `abs(r)` and never `max(r, floor)` — so a reversed
   flow (`-q`) scores `r = -1.0`.
3. Observations are matched only within `max_gap_s` of actual finite readings,
   never extrapolated across missing windows.
"""

from __future__ import annotations

import math
from typing import Any, Sequence


def match_observations(
    mod_times: Sequence[float],
    mod_values: Sequence[float],
    obs_points: Sequence[tuple[float, float]] | None,
    *,
    max_gap_s: float = 3600.0,
) -> tuple[list[float], list[float]]:
    """Pair finite model outputs with linear-interpolated observations strictly within `max_gap_s`."""
    if not obs_points or not mod_times or len(mod_times) != len(mod_values):
        return [], []
    clean_obs = sorted(
        (float(t), float(v))
        for t, v in obs_points
        if t is not None and v is not None and math.isfinite(float(t)) and math.isfinite(float(v))
    )
    if len(clean_obs) < 2:
        return [], []

    ot = [p[0] for p in clean_obs]
    ov = [p[1] for p in clean_obs]
    n_obs = len(ot)
    idx = 0
    paired_m: list[float] = []
    paired_o: list[float] = []

    for tm_raw, vm_raw in zip(mod_times, mod_values):
        tm = float(tm_raw)
        vm = float(vm_raw)
        if not (math.isfinite(tm) and math.isfinite(vm)):
            continue
        while idx + 1 < n_obs and ot[idx + 1] < tm:
            idx += 1
        if tm < ot[0]:
            if ot[0] - tm <= max_gap_s * 0.25:
                paired_m.append(vm)
                paired_o.append(ov[0])
            continue
        if tm > ot[-1]:
            if tm - ot[-1] <= max_gap_s * 0.25:
                paired_m.append(vm)
                paired_o.append(ov[-1])
            continue
        t_left, t_right = ot[idx], ot[idx + 1]
        gap = t_right - t_left
        if gap > max_gap_s and min(abs(tm - t_left), abs(t_right - tm)) > max_gap_s * 0.5:
            continue
        if gap <= 0.0:
            vo = ov[idx]
        else:
            w = (tm - t_left) / gap
            vo = ov[idx] + w * (ov[idx + 1] - ov[idx])
        paired_m.append(vm)
        paired_o.append(vo)

    return paired_m, paired_o


def signed_pearson_r(mod_vals: Sequence[float], obs_vals: Sequence[float]) -> float | None:
    """Algebraic signed Pearson correlation in [-1.0, +1.0]; returns None if undefined."""
    n = len(mod_vals)
    if n < 2 or len(obs_vals) != n:
        return None
    mm = sum(mod_vals) / n
    mo = sum(obs_vals) / n
    num = 0.0
    dm2 = 0.0
    do2 = 0.0
    for vm, vo in zip(mod_vals, obs_vals):
        am = vm - mm
        ao = vo - mo
        num += am * ao
        dm2 += am * am
        do2 += ao * ao
    den = math.sqrt(dm2 * do2)
    if den <= 1e-15 or not math.isfinite(den):
        return None
    return max(-1.0, min(1.0, num / den))


def assign_verdict(
    score: float | None,
    incumbent_score: float | None,
    *,
    n_pairs: int,
    min_pairs: int = 10,
    signed_corr: float | None = None,
    require_positive_corr: bool = False,
    close_rel_margin: float = 0.10,
) -> str | None:
    """Assign GREEN / AMBER / RED strictly when valid paired observations exist; otherwise None."""
    if score is None or not math.isfinite(score) or n_pairs < min_pairs:
        return None
    if require_positive_corr and (signed_corr is None or signed_corr <= 0.0):
        return "RED"
    if incumbent_score is None or not math.isfinite(incumbent_score) or incumbent_score <= 0.0:
        return "AMBER"
    if score < incumbent_score:
        return "GREEN"
    if score <= incumbent_score * (1.0 + close_rel_margin):
        return "AMBER"
    return "RED"


def score_paired_series(
    mod_times: Sequence[float],
    mod_values: Sequence[float],
    obs_points: Sequence[tuple[float, float]] | None,
    *,
    metric: str = "centered_rmse",
    incumbent_score: float | None = None,
    require_positive_corr: bool = False,
    close_rel_margin: float = 0.10,
    min_pairs: int = 10,
    max_gap_s: float = 3600.0,
) -> dict[str, Any]:
    """Score a model time series against real observations with zero synthetic fallbacks."""
    pm, po = match_observations(mod_times, mod_values, obs_points, max_gap_s=max_gap_s)
    n = len(pm)
    if n < min_pairs:
        return {
            "n_pairs": 0 if not obs_points else n,
            "score": None,
            "rmse": None,
            "centered_rmse": None,
            "bias": None,
            "signed_corr": None,
            "verdict": None,
        }

    mm = sum(pm) / n
    mo = sum(po) / n
    bias = mm - mo
    rmse = math.sqrt(sum((vm - vo) ** 2 for vm, vo in zip(pm, po)) / n)
    crmse = math.sqrt(sum(((vm - mm) - (vo - mo)) ** 2 for vm, vo in zip(pm, po)) / n)
    r = signed_pearson_r(pm, po)
    primary = crmse if metric == "centered_rmse" else rmse
    verdict = assign_verdict(
        primary,
        incumbent_score,
        n_pairs=n,
        min_pairs=min_pairs,
        signed_corr=r,
        require_positive_corr=require_positive_corr,
        close_rel_margin=close_rel_margin,
    )
    return {
        "n_pairs": n,
        "score": round(primary, 4),
        "rmse": round(rmse, 4),
        "centered_rmse": round(crmse, 4),
        "bias": round(bias, 4),
        "signed_corr": round(r, 4) if r is not None else None,
        "verdict": verdict,
    }


def median_station_score(station_rows: dict[str, dict[str, Any]]) -> tuple[float | None, int]:
    """Return `(median_score, valid_station_count)` across stations, or `(None, 0)` when none matched."""
    valid = sorted(
        float(row["score"])
        for row in station_rows.values()
        if row.get("score") is not None and math.isfinite(float(row["score"])) and int(row.get("n_pairs", 0)) > 0
    )
    if not valid:
        return None, 0
    m = len(valid)
    mid = m // 2
    med = valid[mid] if (m % 2 == 1) else 0.5 * (valid[mid - 1] + valid[mid])
    return round(med, 4), m
