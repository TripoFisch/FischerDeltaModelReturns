"""Research continuous soil deficit with explicit infiltration, ET and deep loss.

Structure follows USACE HEC-HMS deficit-and-constant loss. No fitted
coefficients, no event reset, and no groundwater/base-flow claim.
"""
from __future__ import annotations

import math

import numpy as np


def simulate(rain, pet, profiles, initial="field_capacity", conductivity="representative"):
    """Return catchment-weighted fluxes for the supported soil fraction only.

    Profiles hold weight, depth_mm, theta_wilting/field_capacity/saturation
    and k_low/representative/high_mm_h. Rain and PET are hourly depths.
    Unsupported area is not silently renormalized into supported profiles.
    """
    rain, pet = np.asarray(rain, dtype=float), np.asarray(pet, dtype=float)
    if rain.shape != pet.shape or rain.ndim != 1 or not len(rain):
        raise ValueError("rain and PET need equal nonempty hourly support")
    if not np.isfinite(rain).all() or not np.isfinite(pet).all() or np.any(rain < 0) or np.any(pet < 0):
        raise ValueError("missing or negative forcing cannot be treated as dry weather")
    if initial not in ("wilting", "field_capacity", "saturation") or conductivity not in ("low", "representative", "high"):
        raise ValueError("unknown prespecified soil case")
    weights = np.array([p["weight"] for p in profiles])
    depth = np.array([p["depth_mm"] for p in profiles])
    wp = np.array([p["theta_wilting"] for p in profiles])
    fc = np.array([p["theta_field_capacity"] for p in profiles])
    sat = np.array([p["theta_saturation"] for p in profiles])
    k = np.array([p[f"k_{conductivity}_mm_h"] for p in profiles])
    if (not profiles or any(not np.isfinite(a).all() for a in (weights, depth, wp, fc, sat, k))
            or np.any(weights <= 0) or weights.sum() > 1 + 1e-10 or np.any(depth <= 0)
            or np.any(wp < 0) or np.any(fc < wp) or np.any(sat <= fc) or np.any(sat > 1) or np.any(k < 0)):
        raise ValueError("invalid soil profile or catchment weights")
    capacity = (sat - wp) * depth
    theta = {"wilting": wp, "field_capacity": fc, "saturation": sat}[initial]
    storage = (theta - wp) * depth
    initial_store = float(weights @ storage)
    flux = {n: np.zeros(len(rain)) for n in ("runoff_mm", "et_mm", "deep_loss_mm", "stored_mm", "residual_mm")}
    max_cell_residual = 0.0
    for i, (precip, demand) in enumerate(zip(rain, pet, strict=True)):
        old = storage.copy()
        fill = np.minimum(precip, np.maximum(0, capacity - storage))
        # Once the deficit is full, further infiltrating rain passes through.
        # Rain is uniform within the hour. The constant-rate stage operates
        # only for the fraction of the hour after the deficit has filled.
        remaining_time = 1 - fill / precip if precip > 0 else np.zeros_like(fill)
        deep = np.minimum(precip - fill, k * remaining_time)
        excess = precip - fill - deep
        storage += fill
        et = np.minimum(demand, storage)
        storage -= et
        residual = precip - excess - deep - et - (storage - old)
        max_cell_residual = max(max_cell_residual, float(np.max(np.abs(residual))))
        for name, values in (("runoff_mm", excess), ("et_mm", et), ("deep_loss_mm", deep),
                             ("stored_mm", storage), ("residual_mm", residual)):
            flux[name][i] = weights @ values
    budget = {"supported_area_fraction": float(weights.sum()), "rain_mm": float(rain.sum() * weights.sum()),
              "initial_stored_mm": initial_store, "final_stored_mm": float(weights @ storage),
              "runoff_mm": float(flux["runoff_mm"].sum()), "et_mm": float(flux["et_mm"].sum()),
              "deep_loss_mm": float(flux["deep_loss_mm"].sum()), "maximum_profile_step_residual_mm": max_cell_residual}
    budget["residual_mm"] = budget["rain_mm"] - sum(budget[k] for k in ("runoff_mm", "et_mm", "deep_loss_mm")) - (budget["final_stored_mm"] - initial_store)
    if not math.isclose(budget["residual_mm"], 0, abs_tol=1e-8) or max_cell_residual > 1e-9:
        raise ValueError("soil water balance failed")
    return flux, budget
