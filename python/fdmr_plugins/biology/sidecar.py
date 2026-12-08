"""Pluggable slow-clock biogeomorphology side-car (issue #276).

Loads a region's data-only organism roster (`biology.toml` or dictionary) that
maps local plants, animals and human clearing policies onto the five generic
physical archetypes of `fdmr_math::biology::SideCar` (`fdmr_py.BioSideCar`):
`submerged_mat`, `floating_mat`, `bank_locker`, `porous_dam` and
`mobile_disturber`.

Hydrodynamic solvers remain completely species-blind: on each daily (or tidal)
slow-clock tick they pass rolling water conditions and receive pure physical
modifiers (`delta_manning_n`, `delta_area_fraction`, `delta_critical_shear_pa`,
`sediment_kick_kg_m2_s`, `bod_pulse_mg_l`).
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

import fdmr_py

ARCHETYPES = frozenset(
    {"submerged_mat", "floating_mat", "bank_locker", "porous_dam", "mobile_disturber"}
)
CLEARING_METHODS = frozenset({"mechanical", "chemical"})


def load_roster(region_dir: Path, filename: str = "biology.toml") -> dict[str, Any] | None:
    """Load a region's optional biogeomorphology roster (`regions/<id>/biology.toml`)."""
    p = Path(region_dir) / filename
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _unwrap_number(val: Any) -> Any:
    """Unwrap `{value = ..., source = 'ref:...'}` tables used in sourced regional TOML files."""
    if isinstance(val, dict) and "value" in val:
        return val["value"]
    return val


def normalize_slot(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize one organism/agent roster entry into a `BioSideCar` slot dict."""
    archetype = raw.get("archetype")
    if archetype not in ARCHETYPES:
        raise ValueError(
            f"biology roster [{raw.get('id', '?')}]: archetype {archetype!r} must be one of {sorted(ARCHETYPES)}"
        )
    slot: dict[str, Any] = {"id": str(raw.get("id", archetype)), "archetype": archetype}
    for key in (
        "initial_state",
        "temp_min_c",
        "temp_max_c",
        "salinity_cap",
        "salinity_cap_psu",
        "light_min",
        "light_min_fraction",
        "max_velocity",
        "max_velocity_m_s",
        "max_depth_m",
        "frost_kill_air_temp_c",
        "growth_rate",
        "senescence_rate_per_day",
        "scour_rate_per_day",
        "salinity_mortality_per_day",
        "max_delta_manning_n",
        "max_blockage_fraction",
        "max_delta_tau_c_pa",
        "max_sediment_kick_kg_m2_s",
        "max_silt_trap_efficiency",
        "max_surface_shade_fraction",
        "full_biomass_bod_g_m2",
        "litter_sod_g_o2_m2_day",
        "stst_swim_speed_m_s",
        "stst_spring_tide_min",
    ):
        if key in raw:
            slot[key] = float(_unwrap_number(raw[key]))
    if "temp_range" in raw:
        lo, hi = _unwrap_number(raw["temp_range"])
        slot["temp_range"] = (float(lo), float(hi))
    if "active_hours" in raw:
        h0, h1 = _unwrap_number(raw["active_hours"])
        slot["active_hours"] = (float(h0), float(h1))
    if "stst_months" in raw:
        m0, m1 = _unwrap_number(raw["stst_months"])
        slot["stst_months"] = (int(m0), int(m1))
    return slot


def normalize_management(raw: dict[str, Any] | None) -> dict[str, Any] | None:
    if not raw:
        return None
    method = str(_unwrap_number(raw.get("method", "mechanical")))
    if method not in CLEARING_METHODS:
        raise ValueError(f"biology management method {method!r} must be one of {sorted(CLEARING_METHODS)}")
    out: dict[str, Any] = {"method": method}
    for key in ("choke_threshold_fraction", "intervention_lag_days", "residual_fraction"):
        if key in raw:
            out[key] = float(_unwrap_number(raw[key]))
    if "permitted_days_of_year" in raw:
        d0, d1 = _unwrap_number(raw["permitted_days_of_year"])
        out["permitted_days_of_year"] = (int(d0), int(d1))
    return out


def build_sidecar(roster: dict[str, Any]) -> fdmr_py.BioSideCar:
    """Construct a stateful `fdmr_py.BioSideCar` from a parsed regional roster dict."""
    organisms = roster.get("organisms", roster.get("slots", []))
    slots = [normalize_slot(item) for item in organisms]
    management = normalize_management(roster.get("management"))
    kwargs: dict[str, Any] = {}
    if "kd_water_per_m" in roster:
        kwargs["kd_water_per_m"] = float(_unwrap_number(roster["kd_water_per_m"]))
    if "kd_ssc_m2_per_kg" in roster:
        kwargs["kd_ssc_m2_per_kg"] = float(_unwrap_number(roster["kd_ssc_m2_per_kg"]))
    return fdmr_py.BioSideCar(slots, management, **kwargs)


def scale_flooded_vegetation_drag(
    sc: fdmr_py.BioSideCar,
    base_cover_fractions: list[float],
    env: dict[str, Any],
    max_drag_per_m: float = 0.045,
) -> list[float]:
    """Scale spatial 2D cover fractions (`0..1`) into pure numerical `drag_per_m` values
    using `BioSideCar`'s current biomass state, keeping `Flooded` / `shallow2d` 100% biology-free (#288).
    """
    _ = sc.evaluate(env)
    states = sc.states()
    biomass_scale = max((float(st) for _, st in states), default=0.0)
    scale = max(0.0, min(1.0, biomass_scale)) * max(0.0, float(max_drag_per_m))
    return [max(0.0, min(1.0, float(c))) * scale for c in base_cover_fractions]
