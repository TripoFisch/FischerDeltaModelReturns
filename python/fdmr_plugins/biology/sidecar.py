"""Pluggable slow-clock biogeomorphology side-car and flow-disturbance / ENSO
telemetry contract (issues #276, #288, #294).

Loads a region's data-only organism roster (`biology.toml` or dictionary) that
maps local plants, animals and human clearing policies onto the five generic
physical archetypes of `fdmr_math::biology::SideCar` (`fdmr_py.BioSideCar`):
`submerged_mat`, `floating_mat`, `bank_locker`, `porous_dam` and
`mobile_disturber`.

Hydrodynamic solvers remain completely species-blind: on each daily (or tidal)
slow-clock tick they pass pure physical reach/cell telemetry (`peak_bed_shear_pa`,
`shields_mobilized`, `air_exposure_hours_24h`, `continuous_inundation_days`,
`water_temp_c`, `salinity_psu`, `ssc_mg_l`, `do_mg_l`) plus macro-climatic
context (`climate_oni_c`, `upwelling_anomaly`, `flow_percentile_365d`) and
receive pure physical modifiers (`delta_manning_n`, `delta_area_fraction`,
`delta_critical_shear_pa`, `sediment_kick_kg_m2_s`, `bod_pulse_mg_l`) alongside
ecological hysteresis states (`clean_spawning_gravel_state`, `days_since_scour`,
`redd_scour_hazard`, `floodplain_zooplankton_pulse`, `anoxic_hypoxia_regime`,
`climate_condition_multiplier`).
"""

from __future__ import annotations

import math
import tomllib
from pathlib import Path
from typing import Any

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None

ARCHETYPES = frozenset(
    {"submerged_mat", "floating_mat", "bank_locker", "porous_dam", "mobile_disturber"}
)
CLEARING_METHODS = frozenset({"mechanical", "chemical"})
SYNODIC_MONTH_DAYS = 29.530_588_853  # mean synodic lunar month, days (ref:godin1972)
J2000_NEW_MOON_UTC_S = 947_182_440.0  # J2000 reference new moon epoch, s UTC (#276)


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


def build_telemetry_packet(
    *,
    water_temp_c: float = 18.0,
    salinity_psu: float = 0.2,
    velocity_m_s: float = 0.35,
    depth_m: float = 2.0,
    ssc_mg_l: float = 25.0,
    do_mg_l: float = 8.0,
    peak_bed_shear_pa: float = 0.0,
    shields_mobilized: bool = False,
    air_exposure_hours_24h: float = 0.0,
    continuous_inundation_days: float = 0.0,
    climate_oni_c: float = 0.0,
    upwelling_anomaly: float = 0.0,
    flow_percentile_365d: float = 0.5,
    day_of_year: int = 180,
    month: int | None = None,
    utc_timestamp_s: float | None = None,
    is_flood_tide: bool | None = None,
    air_temp_min_c: float = 10.0,
    air_temp_max_c: float = 24.0,
) -> dict[str, Any]:
    """Construct a validated Core -> `BioSideCar` slow-clock telemetry packet (#294)."""
    pkt: dict[str, Any] = {
        "water_temp_c": float(water_temp_c),
        "salinity_psu": max(float(salinity_psu), 0.0),
        "velocity_m_s": abs(float(velocity_m_s)),
        "depth_m": max(float(depth_m), 0.01),
        "ssc_kg_m3": max(float(ssc_mg_l), 0.0) * 1e-3,
        "do_mg_l": max(float(do_mg_l), 0.0),
        "peak_bed_shear_pa": max(float(peak_bed_shear_pa), 0.0),
        "shields_mobilized": bool(shields_mobilized),
        "air_exposure_hours_24h": min(max(float(air_exposure_hours_24h), 0.0), 24.0),
        "continuous_inundation_days": max(float(continuous_inundation_days), 0.0),
        "climate_oni_c": float(climate_oni_c),
        "upwelling_anomaly": float(upwelling_anomaly),
        "flow_percentile_365d": min(max(float(flow_percentile_365d), 0.0), 1.0),
        "day_of_year": int(day_of_year),
        "air_temp_min_c": float(air_temp_min_c),
        "air_temp_max_c": float(air_temp_max_c),
    }
    if month is not None:
        pkt["month"] = int(month)
    if utc_timestamp_s is not None:
        pkt["utc_timestamp_s"] = float(utc_timestamp_s)
    if is_flood_tide is not None:
        pkt["is_flood_tide"] = bool(is_flood_tide)
    return pkt


class _PurePythonSideCar:
    """Pure-Python fallback matching `fdmr_math::biology::SideCar` (#276, #288, #294)."""

    def __init__(
        self,
        slots: list[dict[str, Any]],
        management: dict[str, Any] | None = None,
        *,
        kd_water_per_m: float = 0.45,
        kd_ssc_m2_per_kg: float = 14.0,
        tau_scour_pa: float = 12.0,
        vulnerable_redd_months: tuple[int, int] | None = None,
    ) -> None:
        self._slots = []
        for raw in slots:
            kind = raw["archetype"]
            defaults = {
                "submerged_mat": {
                    "temp_min_c": 15.0, "temp_max_c": 32.0, "salinity_cap_psu": 3.5,
                    "light_min_fraction": 0.10, "max_velocity_m_s": 1.20, "max_depth_m": 6.0,
                    "frost_kill_air_temp_c": -50.0, "growth_rate": 0.012, "senescence_rate_per_day": 0.008,
                    "scour_rate_per_day": 1.60, "salinity_mortality_per_day": 0.25,
                    "max_delta_manning_n": 0.045, "max_blockage_fraction": 0.35, "max_delta_tau_c_pa": 2.5,
                    "max_sediment_kick_kg_m2_s": 0.0, "max_silt_trap_efficiency": 0.80,
                    "max_surface_shade_fraction": 0.0, "full_biomass_bod_g_m2": 8.0, "litter_sod_g_o2_m2_day": 0.0,
                },
                "floating_mat": {
                    "temp_min_c": 16.0, "temp_max_c": 35.0, "salinity_cap_psu": 2.0,
                    "light_min_fraction": 0.0, "max_velocity_m_s": 0.95, "max_depth_m": 1e9,
                    "frost_kill_air_temp_c": 0.0, "growth_rate": 0.015, "senescence_rate_per_day": 0.010,
                    "scour_rate_per_day": 1.40, "salinity_mortality_per_day": 0.45,
                    "max_delta_manning_n": 0.015, "max_blockage_fraction": 0.18, "max_delta_tau_c_pa": 0.0,
                    "max_sediment_kick_kg_m2_s": 0.0, "max_silt_trap_efficiency": 0.15,
                    "max_surface_shade_fraction": 0.88, "full_biomass_bod_g_m2": 10.0, "litter_sod_g_o2_m2_day": 0.0,
                },
                "bank_locker": {
                    "temp_min_c": 8.0, "temp_max_c": 38.0, "salinity_cap_psu": 12.0,
                    "light_min_fraction": 0.0, "max_velocity_m_s": 3.20, "max_depth_m": 1e9,
                    "frost_kill_air_temp_c": -50.0, "growth_rate": 0.004, "senescence_rate_per_day": 0.001,
                    "scour_rate_per_day": 0.40, "salinity_mortality_per_day": 0.10,
                    "max_delta_manning_n": 0.020, "max_blockage_fraction": 0.15, "max_delta_tau_c_pa": 120.0,
                    "max_sediment_kick_kg_m2_s": 0.0, "max_silt_trap_efficiency": 0.30,
                    "max_surface_shade_fraction": 0.10, "full_biomass_bod_g_m2": 4.0, "litter_sod_g_o2_m2_day": 0.0,
                },
                "porous_dam": {
                    "temp_min_c": 1.0, "temp_max_c": 35.0, "salinity_cap_psu": 5.0,
                    "light_min_fraction": 0.0, "max_velocity_m_s": 1.35, "max_depth_m": 1.50,
                    "frost_kill_air_temp_c": -50.0, "growth_rate": 0.060, "senescence_rate_per_day": 0.002,
                    "scour_rate_per_day": 2.50, "salinity_mortality_per_day": 0.20,
                    "max_delta_manning_n": 0.090, "max_blockage_fraction": 0.55, "max_delta_tau_c_pa": 18.0,
                    "max_sediment_kick_kg_m2_s": 0.0, "max_silt_trap_efficiency": 0.65,
                    "max_surface_shade_fraction": 0.0, "full_biomass_bod_g_m2": 0.0, "litter_sod_g_o2_m2_day": 0.0,
                },
                "mobile_disturber": {
                    "temp_min_c": 32.0, "temp_max_c": 55.0, "salinity_cap_psu": 35.0,
                    "light_min_fraction": 0.0, "max_velocity_m_s": 1.20, "max_depth_m": 1.60,
                    "frost_kill_air_temp_c": -50.0, "growth_rate": 1.0, "senescence_rate_per_day": 1.0,
                    "scour_rate_per_day": 1.0, "salinity_mortality_per_day": 0.0,
                    "max_delta_manning_n": 0.085, "max_blockage_fraction": 0.40, "max_delta_tau_c_pa": 0.0,
                    "max_sediment_kick_kg_m2_s": 0.0020, "max_silt_trap_efficiency": 0.0,
                    "max_surface_shade_fraction": 0.0, "full_biomass_bod_g_m2": 0.0, "litter_sod_g_o2_m2_day": 0.0,
                },
            }[kind].copy()
            if "temp_range" in raw:
                defaults["temp_min_c"], defaults["temp_max_c"] = raw["temp_range"]
            if "salinity_cap" in raw:
                defaults["salinity_cap_psu"] = raw["salinity_cap"]
            if "light_min" in raw:
                defaults["light_min_fraction"] = raw["light_min"]
            if "max_velocity" in raw:
                defaults["max_velocity_m_s"] = raw["max_velocity"]
            for k in list(defaults):
                if k in raw:
                    defaults[k] = float(raw[k])
            defaults["id"] = str(raw.get("id", kind))
            defaults["archetype"] = kind
            defaults["state"] = min(max(float(raw.get("initial_state", 0.05)), 0.0), 1.0)
            self._slots.append(defaults)
        self.management = management
        self.kd_water = float(kd_water_per_m)
        self.kd_ssc = float(kd_ssc_m2_per_kg)
        self.tau_scour_pa = float(tau_scour_pa)
        self.vulnerable_redd_months = vulnerable_redd_months
        self._choked_days = 0.0
        self.clean_gravel_state = 0.25
        self.days_since_scour = float("inf")
        self.redd_scour_hazard = 0.0

    def states(self) -> list[tuple[str, float]]:
        return [(s["id"], float(s["state"])) for s in self._slots]

    def choked_days(self) -> float:
        return self._choked_days

    @staticmethod
    def _month_from_doy(doy: int) -> int:
        ends = (31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 366)
        for idx, e in enumerate(ends, 1):
            if doy <= e:
                return idx
        return 12

    def evaluate(self, env: dict[str, Any], _bod: float = 0.0, _cleared: bool = False) -> dict[str, Any]:
        wt = float(env.get("water_temp_c", 20.0))
        vel = float(env.get("velocity_m_s", 0.35))
        depth = max(float(env.get("depth_m", 2.0)), 0.0)
        ssc = max(float(env.get("ssc_kg_m3", 0.04)), 0.0)
        do_val = float(env.get("do_mg_l", 8.0))
        inund = max(float(env.get("continuous_inundation_days", 0.0)), 0.0)
        oni = float(env.get("climate_oni_c", 0.0))
        upw = float(env.get("upwelling_anomaly", 0.0))
        fp = min(max(float(env.get("flow_percentile_365d", 0.5)), 0.0), 1.0)

        delta_n = blockage = delta_tau = kick = trap = shade = sod = 0.0
        for s in self._slots:
            lvl = float(s["state"])
            if lvl <= 0.0:
                continue
            delta_n += lvl * s["max_delta_manning_n"]
            blockage += lvl * s["max_blockage_fraction"]
            delta_tau += lvl * s["max_delta_tau_c_pa"]
            kick += lvl * s["max_sediment_kick_kg_m2_s"]
            shade += lvl * s["max_surface_shade_fraction"]
            if s["max_silt_trap_efficiency"] > 0.0:
                calm = min(max(1.0 - vel / max(s["max_velocity_m_s"], 0.05), 0.0), 1.0)
                trap += lvl * s["max_silt_trap_efficiency"] * calm
            if s["litter_sod_g_o2_m2_day"] > 0.0 and depth > 0.05:
                sod += lvl * s["litter_sod_g_o2_m2_day"] * (1.065 ** (wt - 20.0))

        silt_trap = min(max(trap, 0.0), 0.95)
        shade_clamped = min(max(shade, 0.0), 0.98)
        eff_ssc = ssc * (1.0 - silt_trap)
        bed_light = math.exp(-(self.kd_water + self.kd_ssc * eff_ssc) * depth) * (1.0 - shade_clamped)

        if inund <= 3.0:
            zoop = 0.0
        elif inund <= 21.0:
            zoop = math.exp(-(((inund - 17.5) / 6.0) ** 2))
        else:
            zoop = math.exp(-(inund - 21.0) / 14.0)

        if inund >= 35.0 and (wt >= 16.0 or do_val < 2.5):
            anoxic = min(max((inund - 35.0) / 15.0, 0.2), 1.0) * min(max(max(2.5 - do_val, 0.2) / 2.5, 0.3), 1.0)
        else:
            anoxic = 0.0

        climate_mult = min(max(1.0 - 0.14 * oni + 0.12 * upw + 0.20 * (fp - 0.5), 0.25), 1.75)

        return {
            "delta_manning_n": max(delta_n, 0.0),
            "delta_area_fraction": min(max(blockage, 0.0), 0.90),
            "delta_critical_shear_pa": max(delta_tau, 0.0),
            "sediment_kick_kg_m2_s": max(kick, 0.0),
            "silt_trap_efficiency": silt_trap,
            "effective_bed_light_fraction": min(max(bed_light, 0.0), 1.0),
            "bod_pulse_mg_l": max(_bod, 0.0),
            "cleared_this_tick": _cleared,
            "benthic_do_demand_mg_l_day": sod / max(depth, 0.20),
            "vertical_migration_m_s": 0.0,
            "clean_spawning_gravel_state": self.clean_gravel_state,
            "days_since_scour": self.days_since_scour,
            "redd_scour_hazard": self.redd_scour_hazard,
            "floodplain_zooplankton_pulse": min(max(zoop, 0.0), 1.0),
            "anoxic_hypoxia_regime": min(max(anoxic, 0.0), 1.0),
            "climate_condition_multiplier": climate_mult,
        }

    def tick(self, env: dict[str, Any], dt_days: float = 1.0) -> dict[str, Any]:
        dt = max(float(dt_days), 0.0)
        if dt == 0.0:
            return self.evaluate(env)
        shear = float(env.get("peak_bed_shear_pa", 0.0))
        mobilized = bool(env.get("shields_mobilized", False))
        scoured = mobilized or (self.tau_scour_pa > 0.0 and shear > self.tau_scour_pa)
        doy = int(env.get("day_of_year", 180))
        month = int(env.get("month", self._month_from_doy(doy)))

        if scoured:
            self.clean_gravel_state = 1.0
            self.days_since_scour = 0.0
            for s in self._slots:
                if s["archetype"] in ("submerged_mat", "porous_dam"):
                    s["state"] = min(s["state"], 0.05)
            if self.vulnerable_redd_months is not None:
                m0, m1 = self.vulnerable_redd_months
                in_win = (m0 <= month <= m1) if m0 <= m1 else (month >= m0 or month <= m1)
                if in_win:
                    self.redd_scour_hazard = 1.0
        else:
            if math.isfinite(self.days_since_scour):
                self.days_since_scour += dt
            clog = 0.008 + 0.18 * max(float(env.get("ssc_kg_m3", 0.04)), 0.0)
            self.clean_gravel_state = min(max(self.clean_gravel_state * math.exp(-clog * dt), 0.05), 1.0)
            self.redd_scour_hazard = min(max(self.redd_scour_hazard * math.exp(-0.07 * dt), 0.0), 1.0)

        bed_light = self.evaluate(env)["effective_bed_light_fraction"]
        wt = float(env.get("water_temp_c", 20.0))
        sal = float(env.get("salinity_psu", 0.1))
        vel = float(env.get("velocity_m_s", 0.35))
        depth = float(env.get("depth_m", 2.0))
        air_exp = float(env.get("air_exposure_hours_24h", 0.0))

        for s in self._slots:
            kind = s["archetype"]
            if scoured and kind in ("submerged_mat", "porous_dam"):
                continue
            st = float(s["state"])
            if kind == "submerged_mat" and air_exp > 3.0:
                des = min(max((air_exp - 3.0) / 6.0, 0.2), 3.0)
                s["state"] = st * math.exp(-1.8 * des * dt)
                continue
            if vel > s["max_velocity_m_s"]:
                exc = (vel - s["max_velocity_m_s"]) / max(s["max_velocity_m_s"], 0.10)
                s["state"] = st * math.exp(-s["scour_rate_per_day"] * (1.0 + 2.0 * exc) * dt)
                continue
            if sal > s["salinity_cap_psu"]:
                s["state"] = st * math.exp(-s["salinity_mortality_per_day"] * max(sal - s["salinity_cap_psu"], 0.2) * dt)
                continue
            in_t = s["temp_min_c"] < wt <= s["temp_max_c"]
            if kind == "submerged_mat" and in_t and depth <= s["max_depth_m"] and bed_light >= s["light_min_fraction"]:
                gdd = (wt - s["temp_min_c"]) * dt
                lf = min(max((bed_light - s["light_min_fraction"]) / max(0.35, s["light_min_fraction"] + 0.05), 0.15), 1.0)
                st += s["growth_rate"] * gdd * lf * (1.0 - st)
            elif kind in ("floating_mat", "bank_locker") and in_t:
                st += s["growth_rate"] * (wt - s["temp_min_c"]) * dt * (1.0 - st)
            elif kind == "porous_dam" and in_t and depth <= s["max_depth_m"] and vel <= 0.65 * s["max_velocity_m_s"]:
                st += s["growth_rate"] * dt * (1.0 - st)
            else:
                st *= math.exp(-s["senescence_rate_per_day"] * dt)
            s["state"] = min(max(st, 0.0), 1.0)
        return self.evaluate(env)


def build_sidecar(roster: dict[str, Any]) -> Any:
    """Construct a stateful `BioSideCar` from a parsed regional roster dict (#276, #294)."""
    organisms = roster.get("organisms", roster.get("slots", []))
    slots = [normalize_slot(item) for item in organisms]
    management = normalize_management(roster.get("management"))
    kwargs: dict[str, Any] = {}
    if "kd_water_per_m" in roster:
        kwargs["kd_water_per_m"] = float(_unwrap_number(roster["kd_water_per_m"]))
    if "kd_ssc_m2_per_kg" in roster:
        kwargs["kd_ssc_m2_per_kg"] = float(_unwrap_number(roster["kd_ssc_m2_per_kg"]))
    if "tau_scour_pa" in roster:
        kwargs["tau_scour_pa"] = float(_unwrap_number(roster["tau_scour_pa"]))
    if "vulnerable_redd_months" in roster:
        m0, m1 = _unwrap_number(roster["vulnerable_redd_months"])
        kwargs["vulnerable_redd_months"] = (int(m0), int(m1))
    if _native is not None and hasattr(_native, "BioSideCar"):
        return _native.BioSideCar(slots, management, **kwargs)
    return _PurePythonSideCar(slots, management, **kwargs)


def scale_flooded_vegetation_drag(
    sc: Any,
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
