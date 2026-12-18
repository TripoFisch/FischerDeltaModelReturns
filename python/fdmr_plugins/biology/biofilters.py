"""Four-guild estuarine bio-filtration & benthic pollutant uptake/depuration engine
(issues #228, #294, #296).

Models how estuarine ecosystems discover, filter, trap, and retain waterborne
pollutants across contrasting geographies without embedding place names or
hardcoded species into core hydraulic math:

1. **Benthic Filter Feeders (`benthic_filter`: oyster reefs, brackish/freshwater clam carpets,
   mussel & cockle beds):**
   - Habitat discovery & climate-driven range envelope (`discover_benthic_habitat`): combines
     mapped survey stations/polygons with intertidal submergence duty cycle (`#296`), substrate
     & bed-shear scour ceiling (`tau_b < tau_scour`), salinity tolerance, and multi-year
     drought/ENSO recruitment shifts (`#294`).
   - Exact two-compartment biokinetic pollutant uptake & depuration (`step_benthic_filter`,
     ref:presser2013se, ref:chapra1997): tracks water-column clearance, pseudofeces biodeposition,
     dynamic tissue concentration `C_tissue(t)` (`µg/g dry`), depuration half-life `t_1/2`
     ("how long they hang on to it"), and clean-water clearance countdown `days_to_clear_criterion`.
2. **Emergent Tidal Marshes & Restored Ponds (`emergent_marsh`, `#228`):**
   - Tidal-prism exchange volume × stem-drag fine-sediment/sorbed-metal/pyrethroid settling trap
     + seasonal biomass & temperature-scaled rhizosphere nutrient uptake (ref:kadlec2009,
     ref:kadlec2016), paired honestly with warm stagnant anoxic `DO` drawdown and
     `Hg -> MeHg` methylation export (`#278`, ref:ullrich2001, ref:guimaraes2000).
3. **Submerged Aquatic Vegetation & Eelgrass Meadows (`sav_meadow`):**
   - Subtidal light & desiccation-gated (`#296`) canopy wave/current damping particle trap and
     epiphytic nutrient/bacteria uptake.
4. **Intertidal Microphytobenthos Biofilms & Overbank Riparian Buffers (`biofilm_riparian`):**
   - Sunlit mudflat diatom EPS `3.5x` critical-shear consolidation (`#296`) and overbank
     floodplain vegetative filtration (`#295`).
"""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None


def _unwrap(val: Any) -> Any:
    if isinstance(val, dict) and "value" in val:
        return val["value"]
    return val


def load_biofilters(region_dir: Path, filename: str = "biofilters.toml") -> dict[str, Any] | None:
    """Load a region's sourced bio-filter & filter-feeder database (`regions/<id>/biofilters.toml`)."""
    p = Path(region_dir) / filename
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def discover_benthic_habitat(
    *,
    salinity_30d_psu: np.ndarray,
    peak_bed_shear_pa: np.ndarray,
    air_exposure_hours_24h: np.ndarray,
    substrate_hard_fraction: np.ndarray,
    guild_cfg: dict[str, Any],
    flow_percentile_365d: float = 0.5,
    climate_oni_c: float = 0.0,
    survey_biomass_g_m2: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """Infer spatial carrying capacity & active dry-tissue biomass (`g dry / m²`) for a benthic
    filter-feeder guild from physical habitat gates, multi-year climate state, and optional survey priors.
    """
    sal = np.asarray(salinity_30d_psu, dtype=float)
    shear = np.asarray(peak_bed_shear_pa, dtype=float)
    air_h = np.asarray(air_exposure_hours_24h, dtype=float)
    hard = np.asarray(substrate_hard_fraction, dtype=float)

    s_min = float(_unwrap(guild_cfg.get("salinity_min_psu", 0.0)))
    s_max = float(_unwrap(guild_cfg.get("salinity_max_psu", 36.0)))
    tau_max = float(_unwrap(guild_cfg.get("max_bed_shear_pa", 8.0)))
    max_air_h = float(_unwrap(guild_cfg.get("max_air_exposure_hours_24h", 8.0)))
    needs_hard = bool(_unwrap(guild_cfg.get("requires_hard_substrate", False)))
    max_bio = float(_unwrap(guild_cfg.get("max_biomass_g_dry_m2", 25.0)))
    drought_sens = float(_unwrap(guild_cfg.get("drought_recruitment_sensitivity", 0.0)))
    oni_sens = float(_unwrap(guild_cfg.get("oni_recruitment_sensitivity", 0.0)))

    # Salinity suitability window with 1.5 psu osmoregulatory shoulders.
    sal_suit = np.where(
        (sal >= s_min) & (sal <= s_max),
        1.0,
        np.where(
            sal < s_min,
            np.clip(1.0 - (s_min - sal) / 2.0, 0.0, 1.0),
            np.clip(1.0 - (sal - s_max) / 4.0, 0.0, 1.0),
        ),
    )
    shear_suit = np.clip(1.0 - np.maximum(shear - 0.6 * tau_max, 0.0) / max(0.4 * tau_max, 0.5), 0.0, 1.0)
    exposure_suit = np.clip(1.0 - np.maximum(air_h - max_air_h, 0.0) / 4.0, 0.0, 1.0)
    substrate_suit = np.clip(hard, 0.05, 1.0) if needs_hard else np.clip(1.0 - 0.5 * hard, 0.35, 1.0)

    # Multi-year drought & ENSO recruitment shift (e.g. drought boosts brackish clam recruitment landward;
    # wet flood years depress brackish clams while expanding freshwater clams).
    drought_anom = 0.5 - min(max(float(flow_percentile_365d), 0.0), 1.0)  # positive in drought
    climate_factor = min(max(1.0 + drought_sens * drought_anom + oni_sens * float(climate_oni_c), 0.25), 1.85)

    suitability = np.clip(sal_suit * shear_suit * exposure_suit * substrate_suit, 0.0, 1.0)
    inferred_biomass = max_bio * suitability * climate_factor
    if survey_biomass_g_m2 is not None:
        surv = np.asarray(survey_biomass_g_m2, dtype=float)
        # Blend observed survey grab density where finite, modulated by live survival suitability & climate shift.
        active_biomass = np.where(np.isfinite(surv), surv * np.sqrt(np.maximum(suitability, 0.04)) * climate_factor, inferred_biomass)
    else:
        active_biomass = inferred_biomass

    return {
        "suitability": suitability,
        "biomass_g_dry_m2": np.maximum(active_biomass, 0.0),
        "climate_factor": np.full(sal.shape, climate_factor, dtype=float),
    }


def step_benthic_filter(
    tissue_ug_g_dry: float,
    dissolved_ug_l: float,
    particulate_ug_g: float,
    *,
    water_temp_c: float,
    salinity_psu: float,
    ssc_mg_l: float,
    do_mg_l: float = 8.0,
    depth_m: float = 2.0,
    air_exposure_hours_24h: float = 0.0,
    criterion_ug_g_dry: float = 0.0,
    params: dict[str, float],
    dt_days: float = 1.0,
) -> dict[str, float]:
    """Advance one benthic filter-feeder bed + pollutant compartment over `dt_days`
    using exact two-compartment biokinetic uptake & depuration (ref:presser2013se, ref:chapra1997).
    """
    clean_params = {k: float(_unwrap(v)) for k, v in params.items() if isinstance(_unwrap(v), (int, float))}
    if _native is not None and hasattr(_native, "bio_step_benthic_filter"):
        res = _native.bio_step_benthic_filter(
            float(tissue_ug_g_dry),
            float(dissolved_ug_l),
            float(particulate_ug_g),
            float(water_temp_c),
            float(salinity_psu),
            float(ssc_mg_l),
            float(do_mg_l),
            float(depth_m),
            float(air_exposure_hours_24h),
            float(criterion_ug_g_dry),
            clean_params,
            float(dt_days),
        )
        return {str(k): float(v) for k, v in res.items()}

    theta = clean_params.get("theta", 1.05)
    if theta <= 0.5:
        theta = 1.05
    tf = theta ** (float(water_temp_c) - 20.0)
    ke = max(clean_params.get("ke_per_day_20c", 0.03), 1e-5) * tf
    g_som = max(clean_params.get("somatic_growth_per_day", 0.0), 0.0)
    k_eff = ke + g_som
    half_life = math.log(2.0) / k_eff

    submergence = min(max(1.0 - min(max(float(air_exposure_hours_24h), 0.0), 24.0) / 24.0, 0.0), 1.0)
    s_min = clean_params.get("salinity_min_psu", 0.0)
    s_max = clean_params.get("salinity_max_psu", 40.0)
    if salinity_psu < s_min:
        sal_gate = min(max((salinity_psu - (s_min - 2.0)) / 2.0, 0.0), 1.0)
    elif salinity_psu > s_max:
        sal_gate = min(max(((s_max + 4.0) - salinity_psu) / 4.0, 0.0), 1.0)
    else:
        sal_gate = 1.0
    hyp_do = max(clean_params.get("hypoxia_do_mg_l", 2.0), 0.5)
    do_gate = 1.0 if do_mg_l >= hyp_do else min(max(do_mg_l / hyp_do, 0.0), 1.0)
    phi_open = min(max(submergence * sal_gate * do_gate, 0.0), 1.0)

    biomass = max(clean_params.get("biomass_g_dry_m2", 10.0), 0.0)
    cr_spec = max(clean_params.get("clearance_m3_g_day_20c", 0.08), 0.0)
    cr_areal = biomass * cr_spec * tf * phi_open
    h = max(float(depth_m), 0.20)
    dt = max(float(dt_days), 0.0)
    filtered_frac = 1.0 - math.exp(-(cr_areal / h) * dt) if dt > 0.0 else 0.0

    ssc = max(float(ssc_mg_l), 0.0)
    pf_ssc = clean_params.get("pseudofeces_ssc_mg_l", 150.0)
    ingest_throttle = min(max(pf_ssc / ssc, 0.10), 1.0) if pf_ssc > 0.0 and ssc > pf_ssc else 1.0
    ku = max(clean_params.get("ku_l_g_day_20c", 0.05), 0.0) * tf
    ir = max(clean_params.get("ingestion_g_g_day_20c", 0.12), 0.0) * tf * ingest_throttle
    ae = min(max(clean_params.get("assimilation_efficiency", 0.50), 0.0), 1.0)
    influx = phi_open * (ku * max(float(dissolved_ug_l), 0.0) + ae * ir * max(float(particulate_ug_g), 0.0))

    c0 = max(float(tissue_ug_g_dry), 0.0)
    if dt > 0.0:
        decay = math.exp(-k_eff * dt)
        c_ss = influx / k_eff
        c_new = max(c_ss + (c0 - c_ss) * decay, 0.0)
    else:
        c_new = c0

    crit = float(criterion_ug_g_dry)
    clear_days = math.log(c_new / crit) / k_eff if crit > 0.0 and c_new > crit else 0.0
    biodeposit = cr_areal * ssc * 0.85

    return {
        "tissue_ug_g_dry": c_new,
        "water_filtered_fraction": min(max(filtered_frac, 0.0), 1.0),
        "valve_open_fraction": phi_open,
        "depuration_half_life_days": half_life,
        "days_to_clear_criterion": clear_days,
        "biodeposit_g_m2_day": biodeposit,
    }


def evaluate_marsh_biofilter(
    *,
    marsh_area_m2: float,
    tidal_prism_m3_per_tide: float,
    mean_depth_on_plain_m: float,
    vegetation_biomass_state: float,
    water_temp_c: float,
    do_mg_l: float,
    residence_days: float,
    inflowing_ssc_mg_l: float,
    inflowing_nitrate_mg_l: float = 0.0,
    inflowing_phosphate_mg_l: float = 0.0,
    inflowing_hg_ng_l: float = 0.0,
    nitrate_k20_m_yr: float = 30.6,
    nitrate_theta: float = 1.102,
    phosphate_k20_m_yr: float = 10.0,
    phosphate_theta: float = 1.012,
    tides_per_day: float = 1.932,
) -> dict[str, float]:
    """Evaluate emergent tidal-marsh / restored-pond bio-filtration & anoxic MeHg flip (#228, #278).

    Uses Kadlec & Wallace (2009, 2016; ref:kadlec2009, ref:kadlec2016) areal uptake scaled by
    live plant state, stem-drag sediment/sorbed-pollutant settling, and anoxic methylation
    below 2 mg O2/L (ref:ullrich2001, ref:guimaraes2000).
    """
    area = max(float(marsh_area_m2), 0.0)
    prism_day = max(float(tidal_prism_m3_per_tide), 0.0) * max(float(tides_per_day), 0.0)
    veg = min(max(float(vegetation_biomass_state), 0.05), 1.0)
    h_plain = max(float(mean_depth_on_plain_m), 0.10)
    res_d = max(float(residence_days), 0.05)

    # 1. Vegetative stem-drag fine-sediment & sorbed-metal/pyrethroid trapping efficiency.
    ws_fine_m_day = 8.64  # ~1e-4 m/s flocculated estuarine silt settling on vegetated marsh platform
    settle_eff = 1.0 - math.exp(-(ws_fine_m_day / h_plain) * res_d * (0.35 + 0.65 * veg))
    sediment_trapped_kg_day = prism_day * max(float(inflowing_ssc_mg_l), 0.0) * 1e-3 * settle_eff

    # 2. Rhizosphere & plant areal nutrient removal (m/yr -> m/day).
    kn_m_day = (float(nitrate_k20_m_yr) / 365.25) * (float(nitrate_theta) ** (float(water_temp_c) - 20.0)) * (0.25 + 0.75 * veg)
    kp_m_day = (float(phosphate_k20_m_yr) / 365.25) * (float(phosphate_theta) ** (float(water_temp_c) - 20.0)) * (0.25 + 0.75 * veg)
    no3_eff = 1.0 - math.exp(-(kn_m_day / h_plain) * res_d)
    po4_eff = 1.0 - math.exp(-(kp_m_day / h_plain) * res_d)
    nitrate_removed_kg_day = prism_day * max(float(inflowing_nitrate_mg_l), 0.0) * 1e-3 * no3_eff
    phosphate_removed_kg_day = prism_day * max(float(inflowing_phosphate_mg_l), 0.0) * 1e-3 * po4_eff

    # 3. Honest anoxic flip-side (#278): warm, long-residence low-DO wetlands methylate Hg -> MeHg!
    k_mehg_20 = 0.015 if float(do_mg_l) < 2.0 else 0.0001
    k_mehg = k_mehg_20 * (1.07 ** (float(water_temp_c) - 20.0))
    # Dissolved + newly mobilized porewater Hg converted during residence time on marsh plain.
    mehg_fraction_produced = 1.0 - math.exp(-k_mehg * res_d)
    mehg_exported_mg_day = prism_day * max(float(inflowing_hg_ng_l), 0.0) * 1e-6 * mehg_fraction_produced

    return {
        "marsh_area_km2": round(area / 1e6, 4),
        "daily_exchange_m3": prism_day,
        "sediment_trap_efficiency": settle_eff,
        "sediment_trapped_kg_day": sediment_trapped_kg_day,
        "nitrate_removal_efficiency": no3_eff,
        "nitrate_removed_kg_day": nitrate_removed_kg_day,
        "phosphate_removal_efficiency": po4_eff,
        "phosphate_removed_kg_day": phosphate_removed_kg_day,
        "anoxic_methylation_active": float(float(do_mg_l) < 2.0 and res_d >= 3.0),
        "mehg_exported_mg_day": mehg_exported_mg_day,
    }


@dataclass
class BenthicBedTracker:
    """Multi-pollutant stateful tracker for a regional oyster/clam/mussel guild (#294)."""

    guild_id: str
    guild_cfg: dict[str, Any]
    pollutant_kinetics: dict[str, dict[str, Any]]
    tissue_burdens_ug_g: dict[str, float] = field(default_factory=dict)

    def step_all(
        self,
        *,
        biomass_g_dry_m2: float,
        water_temp_c: float,
        salinity_psu: float,
        ssc_mg_l: float,
        do_mg_l: float,
        depth_m: float,
        air_exposure_hours_24h: float,
        water_pollutants: dict[str, tuple[float, float]],  # {pollutant_id: (dissolved_ug_l, particulate_ug_g)}
        dt_days: float = 1.0,
    ) -> dict[str, dict[str, float]]:
        """Advance every tracked pollutant in this filter-feeder bed over `dt_days`."""
        base_params = {
            "biomass_g_dry_m2": float(biomass_g_dry_m2),
            "clearance_m3_g_day_20c": float(_unwrap(self.guild_cfg.get("clearance_m3_g_day_20c", 0.08))),
            "salinity_min_psu": float(_unwrap(self.guild_cfg.get("salinity_min_psu", 0.0))),
            "salinity_max_psu": float(_unwrap(self.guild_cfg.get("salinity_max_psu", 36.0))),
            "pseudofeces_ssc_mg_l": float(_unwrap(self.guild_cfg.get("pseudofeces_ssc_mg_l", 150.0))),
            "hypoxia_do_mg_l": float(_unwrap(self.guild_cfg.get("hypoxia_do_mg_l", 2.0))),
            "ingestion_g_g_day_20c": float(_unwrap(self.guild_cfg.get("ingestion_g_g_day_20c", 0.14))),
        }
        report: dict[str, dict[str, float]] = {}
        for pol_id, kin in self.pollutant_kinetics.items():
            diss, part = water_pollutants.get(pol_id, (0.0, 0.0))
            p_merged = {
                **base_params,
                "ku_l_g_day_20c": float(_unwrap(kin.get("ku_l_g_day_20c", 0.04))),
                "assimilation_efficiency": float(_unwrap(kin.get("assimilation_efficiency", 0.50))),
                "ke_per_day_20c": float(_unwrap(kin.get("ke_per_day_20c", 0.03))),
                "theta": float(_unwrap(kin.get("theta", 1.05))),
            }
            crit = float(_unwrap(kin.get("criterion_ug_g_dry", 0.0)))
            c_prev = self.tissue_burdens_ug_g.get(pol_id, 0.0)
            res = step_benthic_filter(
                c_prev,
                diss,
                part,
                water_temp_c=water_temp_c,
                salinity_psu=salinity_psu,
                ssc_mg_l=ssc_mg_l,
                do_mg_l=do_mg_l,
                depth_m=depth_m,
                air_exposure_hours_24h=air_exposure_hours_24h,
                criterion_ug_g_dry=crit,
                params=p_merged,
                dt_days=dt_days,
            )
            self.tissue_burdens_ug_g[pol_id] = res["tissue_ug_g_dry"]
            report[pol_id] = res
        return report
