"""Declared descriptive diagnostics; these functions never correct predictions."""
from __future__ import annotations
import numpy as np

M2_SPEED_DEG_PER_HOUR = 28.9841042


def errors(model, observed):
    model, observed = np.asarray(model), np.asarray(observed)
    if not len(model):
        return {"n": 0}
    difference = model-observed
    bias = float(difference.mean())
    centered = difference-bias
    modeled, measured = model-model.mean(), observed-observed.mean()
    norm = float(np.linalg.norm(modeled)*np.linalg.norm(measured))
    return {"n": len(model), "mae": float(np.mean(abs(difference))), "rmse": float(np.sqrt(np.mean(difference**2))),
        "bias": bias, "centered_rmse": float(np.sqrt(np.mean(centered**2))),
        "mean_model": float(model.mean()), "mean_observed": float(observed.mean()),
        "sd_model": float(model.std()), "sd_observed": float(observed.std()),
        "centered_correlation": float(np.dot(modeled, measured)/norm) if norm else None,
        "mse_bias_fraction": float(bias**2/np.mean(difference**2)) if np.any(difference) else None}


def tidal(t, model, observed):
    """Fit the same declared basis and timestamps; report phase only when resolved."""
    if len(t) < 672:
        return {"interpretable": False, "reason": "fewer than 672 common samples"}
    hours = (np.asarray(t)-np.mean(t))/3600
    omega = np.deg2rad(M2_SPEED_DEG_PER_HOUR)
    basis = np.column_stack((np.ones(len(t)), hours/np.ptp(hours), np.cos(omega*hours), np.sin(omega*hours),
                             np.cos(2*np.pi*hours/24), np.sin(2*np.pi*hours/24)))
    coef, _, rank, singular = np.linalg.lstsq(basis, np.column_stack((model, observed)), rcond=None)
    amplitude = np.hypot(coef[2], coef[3])
    phase = np.arctan2(coef[3], coef[2])
    delta = (phase[0]-phase[1]+np.pi)%(2*np.pi)-np.pi
    threshold = max(5., .1*float(np.std(observed)))
    condition = float(singular[0]/singular[-1])
    resolved = bool(rank == basis.shape[1] and condition < 1e6 and (amplitude >= threshold).all())
    return {"interpretable": resolved, "reason": None if resolved else "weak reference oscillation or ill-conditioned fit",
        "amplitude_model": float(amplitude[0]), "amplitude_observed": float(amplitude[1]),
        "amplitude_ratio": float(amplitude[0]/amplitude[1]) if amplitude[1] else None,
        "peak_lag_hours_model_late_positive": float(delta/omega) if resolved else None,
        "phase_threshold_uScm": threshold, "rank": int(rank), "condition": condition,
        "fit_residual_rmse": np.sqrt(np.mean((basis@coef-np.column_stack((model, observed)))**2, axis=0)).tolist()}


def alignment(a, b):
    denominator = float(np.linalg.norm(a)*np.linalg.norm(b))
    return float(np.dot(a, b)/denominator) if denominator else None


def sensitivity(low, high, free, observed):
    effect = (np.asarray(high)-low)/2
    error = np.asarray(free)-observed
    effect_rms = float(np.sqrt(np.mean(effect**2))) if len(effect) else None
    error_rms = float(np.sqrt(np.mean(error**2))) if len(error) else None
    return {"n": len(effect), "rms_response_to_10pct": effect_rms,
            "mean_response_to_10pct": float(np.mean(effect)) if len(effect) else None,
            "response_rms_over_baseline_error_rms": effect_rms/error_rms if error_rms else None,
            "cosine_with_baseline_model_minus_observed": alignment(effect, error)}


def evaluate(t, observed, branches, flow):
    mask = np.isfinite(observed) & (observed >= 0)
    for values in branches.values():
        mask &= np.isfinite(values)
    result = {"common_samples": int(mask.sum()), "expected_samples": len(t), "branches": {}, "regimes": {}, "days": []}
    for name, values in branches.items():
        result["branches"][name] = {**errors(values[mask], observed[mask]), "tidal": tidal(t[mask], values[mask], observed[mask])}
    # The experiment's first sampled time is origin+900 seconds.
    origin = int(t[0])-900
    regimes = {"days_1_3": t <= origin+3*86400, "days_4_7": (t>origin+3*86400)&(t<=origin+7*86400),
        "days_8_14": t>origin+7*86400, "positive_channel_flow": flow>1.,
        "negative_channel_flow": flow < -1., "slack_channel_flow": abs(flow)<=1.}
    for name, selected in regimes.items():
        kept = mask & selected
        result["regimes"][name] = {"common_samples": int(kept.sum()),
            "branches": {key: errors(value[kept], observed[kept]) for key,value in branches.items()}}
    for day in range(14):
        kept = mask & (t>origin+day*86400) & (t<=origin+(day+1)*86400)
        n = int(kept.sum())
        row = {"window_day": day+1, "common_samples": n, "accepted": n>=48}
        if n>=48:
            row["observed"] = float(observed[kept].mean())
            row["means"] = {key: float(values[kept].mean()) for key,values in branches.items()}
        result["days"].append(row)
    result["sensitivity"] = {}
    for name in ("boundary", "initial"):
        result["sensitivity"][name] = sensitivity(branches[name+"_low"][mask], branches[name+"_high"][mask],
            branches["ec_free"][mask], observed[mask])
        result["sensitivity"][name]["day_groups"] = {group: sensitivity(branches[name+"_low"][mask&sel],
            branches[name+"_high"][mask&sel], branches["ec_free"][mask&sel], observed[mask&sel])
            for group, sel in regimes.items() if group.startswith("days_")}
    result["sensitivity"]["boundary_initial_cosine"] = alignment(
        (branches["boundary_high"]-branches["boundary_low"])[mask],
        (branches["initial_high"]-branches["initial_low"])[mask])
    return result, mask
