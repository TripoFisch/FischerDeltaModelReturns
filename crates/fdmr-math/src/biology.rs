//! Slow-clock biogeomorphology and environmental niche calculations (#19, #28, #276).
//!
//! Pure calculation, with nothing about any place or species taxonomy in it:
//! regional rosters map local organisms onto five physical archetypes and
//! environmental niche bands. Hydrodynamic blocks stay species-blind, reading
//! back only physical channel modifiers (`PhysicalModifiers`) on a slow clock
//! (daily or tidal cycle, plus diurnal sub-states for mobile disturbers):
//!
//! - extra Manning roughness `delta_manning_n` (Arcement and Schneider 1989,
//!   ref:arcement1989);
//! - open cross-section blockage fraction `delta_area_fraction` (Chow 1959,
//!   ref:chow1959; vegetation canopy drag, `ref:schism_vegetation`);
//! - critical bed and bank shear-stress increment `delta_critical_shear_pa`;
//! - active bioturbation and localized scour resuspension `sediment_kick_kg_m2_s`;
//! - underwater light attenuation by Beer-Lambert's law with suspended solids
//!   and floating-canopy shading (`bed_light_fraction`; Chapra et al. 2008,
//!   ref:chapra2008qual2k);
//! - acute carbonaceous biochemical oxygen demand `bod_pulse_mg_l` injected
//!   when standing biomass is chemically cleared in place (Chapra 1997,
//!   ref:chapra1997);
//! - environmental band suitability (`band_score`, ref:sellheim2022) and
//!   temperature-salinity bloom gates (`bloom_class`, ref:bergsutula2015).

/// Maximum total cross-sectional blockage fraction (`delta A / A`) allowed from
/// biological obstruction so open-channel division by effective area stays bounded
/// (Chow 1959, ref:chow1959).
pub const MAX_BIO_BLOCKAGE_FRACTION: f64 = 0.90;

/// Clear-water background photosynthetically active light extinction coefficient,
/// 1/m (Chapra et al. 2008, ref:chapra2008qual2k).
pub const DEFAULT_KD_WATER_PER_M: f64 = 0.45;

/// Specific light-extinction slope per unit suspended-sediment concentration,
/// m²/kg (0.014 L/mg/m = 14.0 m²/kg; Chapra et al. 2008, ref:chapra2008qual2k).
pub const DEFAULT_KD_SSC_M2_PER_KG: f64 = 14.0;

/// Minimum water depth, m, used when converting areal decayed biomass oxygen
/// demand into an in-stream concentration pulse (Chapra 1997, ref:chapra1997).
pub const MIN_BOD_MIXING_DEPTH_M: f64 = 0.20;

/// Mean synodic lunar month (new moon to new moon), days (`#276`).
pub const SYNODIC_MONTH_DAYS: f64 = 29.530_588_853;

/// Astronomical J2000 reference new-moon epoch (`2000-01-06 18:14:00 UTC`), s since 1970-01-01 (`#276`).
pub const J2000_NEW_MOON_UTC_S: f64 = 947_182_440.0;

/// Four meteorological/ecological seasons resolved inside the biology side-car (`#276`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Season {
    Winter,
    Spring,
    Summer,
    Autumn,
}

impl Season {
    /// Canonical lowercase name for contract and Python serialization.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Winter => "winter",
            Self::Spring => "spring",
            Self::Summer => "summer",
            Self::Autumn => "autumn",
        }
    }

    /// Season from calendar `month` (`1..=12`) and hemisphere (`southern_hemisphere = false` -> boreal).
    #[must_use]
    pub const fn from_month(month: u8, southern_hemisphere: bool) -> Self {
        let boreal = match month {
            3..=5 => Self::Spring,
            6..=8 => Self::Summer,
            9..=11 => Self::Autumn,
            _ => Self::Winter,
        };
        if !southern_hemisphere {
            return boreal;
        }
        match boreal {
            Self::Winter => Self::Summer,
            Self::Spring => Self::Autumn,
            Self::Summer => Self::Winter,
            Self::Autumn => Self::Spring,
        }
    }
}

/// Calendar month (`1..=12`) from 365-day calendar `day_of_year` (`1..=366`).
#[must_use]
pub const fn month_from_day_of_year(day_of_year: u16) -> u8 {
    match day_of_year {
        0..=31 => 1,
        32..=59 => 2,
        60..=90 => 3,
        91..=120 => 4,
        121..=151 => 5,
        152..=181 => 6,
        182..=212 => 7,
        213..=243 => 8,
        244..=273 => 9,
        274..=304 => 10,
        305..=334 => 11,
        _ => 12,
    }
}

/// Normalized synodic lunar phase in `[0.0, 1.0)` (`0.0` = new moon, `0.5` = full moon)
/// computed deterministically from Unix timestamp `utc_s` (s since 1970-01-01).
#[must_use]
pub fn lunar_phase_from_utc(utc_s: f64) -> f64 {
    if !utc_s.is_finite() {
        return 0.0;
    }
    let period_s = SYNODIC_MONTH_DAYS * 86_400.0;
    (utc_s - J2000_NEW_MOON_UTC_S).rem_euclid(period_s) / period_s
}

/// Fortnightly spring-neap alignment index `cos(4 * pi * lunar_phase)` in `[-1.0, 1.0]`:
/// `+1.0` at new/full moon spring tides (`phase = 0.0, 0.5`), `-1.0` at first/third quarter neap tides.
#[must_use]
pub fn spring_neap_index(lunar_phase: f64) -> f64 {
    (2.0 * std::f64::consts::TAU * lunar_phase).cos()
}

/// Pure column dissolved-oxygen advance (mg/L) under inundated floodplain leaf-litter / benthic
/// oxygen demand (`benthic_do_demand_mg_l_day` from [`PhysicalModifiers`]) and atmospheric
/// reaeration (`#278`, `ref:chapra2008qual2k`, `ref:guimaraes2000`).
#[must_use]
pub fn step_dissolved_oxygen_column(
    do_mg_l: f64,
    water_temp_c: f64,
    velocity_m_s: f64,
    depth_m: f64,
    benthic_do_demand_mg_l_day: f64,
    reaeration_factor: f64,
    dt_s: f64,
) -> f64 {
    if !dt_s.is_finite() || dt_s <= 0.0 {
        return do_mg_l.max(0.0);
    }
    let sat = crate::fate::oxygen_saturation(water_temp_c);
    let ka_20 = crate::fate::reaeration(velocity_m_s, depth_m.max(MIN_BOD_MIXING_DEPTH_M));
    let ka = crate::fate::arrhenius(ka_20, 1.024, water_temp_c) * reaeration_factor.clamp(0.0, 2.0);
    let sink_per_s = benthic_do_demand_mg_l_day.max(0.0) / 86_400.0;
    if ka > 1e-12 {
        let c_inf = sat - sink_per_s / ka;
        let decay = (-ka * dt_s).exp();
        (c_inf + (do_mg_l.max(0.0) - c_inf) * decay).clamp(0.0, sat.max(do_mg_l))
    } else {
        (do_mg_l.max(0.0) - sink_per_s * dt_s).max(0.0)
    }
}

/// One upper-bounded environmental suitability band (`value < below`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SuitabilityBand {
    /// Strict upper threshold for this band (ascending across a rule's list).
    pub below: f64,
    /// Suitability factor (0 to 1) outside migration months.
    pub score: f64,
    /// Suitability factor (0 to 1) during migration months.
    pub score_in_migration: f64,
}

/// Validate that `bands` are strictly ordered by ascending `below` and finite.
///
/// # Errors
/// Returns an error message if any `below` threshold is non-finite or not
/// strictly greater than the preceding band's `below`.
pub fn validate_bands(bands: &[SuitabilityBand]) -> Result<(), &'static str> {
    for pair in bands.windows(2) {
        if !pair[0].below.is_finite()
            || !pair[1].below.is_finite()
            || pair[0].below >= pair[1].below
        {
            return Err("suitability bands must have finite, strictly rising `below` bounds");
        }
    }
    if let Some(first) = bands.first() {
        if !first.below.is_finite() {
            return Err("suitability bands must have finite `below` bounds");
        }
    }
    Ok(())
}

/// Environmental suitability score for `value` from ordered `bands` (ref:sellheim2022).
/// Returns `f64::NAN` if `value` is not finite or exceeds every band's `below`.
#[must_use]
pub fn band_score(value: f64, bands: &[SuitabilityBand], migrating: bool) -> f64 {
    if !value.is_finite() {
        return f64::NAN;
    }
    for b in bands {
        if value < b.below {
            return if migrating {
                b.score_in_migration
            } else {
                b.score
            };
        }
    }
    f64::NAN
}

/// Vectorized suitability scores over `values`, validating band ordering first.
///
/// # Errors
/// Returns an error message if `bands` fail [`validate_bands`].
pub fn band_scores(
    values: &[f64],
    bands: &[SuitabilityBand],
    migrating: bool,
) -> Result<Vec<f64>, &'static str> {
    validate_bands(bands)?;
    Ok(values
        .iter()
        .map(|&v| band_score(v, bands, migrating))
        .collect())
}

/// Phytoplankton/cyanobacteria niche class from water temperature (°C) and
/// salinity (psu) (ref:bergsutula2015):
/// `-1` unknown (non-finite), `0` unlikely (`salinity >= salinity_below_psu` or
/// `temp_c < gate_temp_c`), `1` possible, `2` likely (`temp_c >= strong_temp_c`).
#[must_use]
pub fn bloom_class(
    temp_c: f64,
    salinity_psu: f64,
    gate_temp_c: f64,
    strong_temp_c: f64,
    salinity_below_psu: f64,
) -> i8 {
    if !temp_c.is_finite() || !salinity_psu.is_finite() {
        return -1;
    }
    if salinity_psu >= salinity_below_psu || temp_c < gate_temp_c {
        0
    } else if temp_c >= strong_temp_c {
        2
    } else {
        1
    }
}

/// Fraction of surface photosynthetically active light reaching the bed at
/// `depth_m` under Beer-Lambert extinction and floating-canopy `shade_fraction`
/// (Chapra et al. 2008, ref:chapra2008qual2k).
#[must_use]
pub fn bed_light_fraction(
    depth_m: f64,
    ssc_kg_m3: f64,
    shade_fraction: f64,
    kd_water_per_m: f64,
    kd_ssc_m2_per_kg: f64,
) -> f64 {
    let h = depth_m.max(0.0);
    let ssc = ssc_kg_m3.max(0.0);
    let shade = shade_fraction.clamp(0.0, 1.0);
    let kd = kd_water_per_m.max(0.0) + kd_ssc_m2_per_kg.max(0.0) * ssc;
    ((-kd * h).exp() * (1.0 - shade)).clamp(0.0, 1.0)
}

/// The five generic physical archetypes of the slow-clock biogeomorphology engine (#276).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ArchetypeKind {
    /// Rooted benthic mats adding bed roughness `delta n` and trapping fine silt,
    /// clearing the water column to drive positive bed-light feedback.
    SubmergedMat,
    /// Surface-floating canopy mats shading the bed, killed by hard air frost
    /// and flushed by high velocity or salinity.
    FloatingMat,
    /// Deep-rooted bank and bar colonizers spiking critical shear stress `delta tau_c`
    /// and narrowing mobile channel cross-sections.
    BankLocker,
    /// Low-velocity leaky channel-spanning structures creating backwater blockage
    /// until scoured out by a flood pulse.
    PorousDam,
    /// Diurnal or thermally triggered wading herds or mobile dredges creating a
    /// temporary porous weir and kicking up bed sediment.
    MobileDisturber,
}

/// Regional data-only niche envelope and physical effect caps for one archetype slot.
#[derive(Debug, Clone, PartialEq)]
pub struct NicheEnvelope {
    /// Physical archetype behavior.
    pub kind: ArchetypeKind,
    /// Minimum water temperature (°C) for positive growth (or minimum air/water trigger for disturbers).
    pub temp_min_c: f64,
    /// Upper water temperature (°C) of the viable growth window.
    pub temp_max_c: f64,
    /// Salinity threshold (psu) above which freshwater biomass senesces rapidly.
    pub salinity_cap_psu: f64,
    /// Minimum bed-light fraction (`I_bed / I_0`, 0 to 1) required by `SubmergedMat`.
    pub light_min_fraction: f64,
    /// Hydraulic velocity threshold (m/s): above this, mats/dams scour out (or disturbers avoid wading).
    pub max_velocity_m_s: f64,
    /// Maximum water depth (m) for dam construction or wading disturbers (`f64::INFINITY` if unbounded).
    pub max_depth_m: f64,
    /// Minimum air temperature (°C) below which air-exposed `FloatingMat` suffers frost mortality.
    pub frost_kill_air_temp_c: f64,
    /// Diurnal active solar-hour window `(start_hour, end_hour)` in `0.0..=24.0` for `MobileDisturber`.
    pub active_hours: (f64, f64),
    /// Logistic growth rate per Growing Degree Day (`1 / (degC * day)`) or daily construction rate for `PorousDam`.
    pub growth_rate: f64,
    /// Natural cold/shaded senescence rate (`1 / day`) during metabolic coma (without velocity scour).
    pub senescence_rate_per_day: f64,
    /// High-velocity hydraulic scour removal rate (`1 / day`) when `velocity_m_s > max_velocity_m_s`.
    pub scour_rate_per_day: f64,
    /// Salinity mortality rate (`1 / day`) when `salinity_psu > salinity_cap_psu`.
    pub salinity_mortality_per_day: f64,
    /// Extra Manning roughness `delta n` at full state (`state == 1.0`) (ref:arcement1989).
    pub max_delta_manning_n: f64,
    /// Cross-sectional area blockage fraction `delta A / A` at full state (ref:chow1959).
    pub max_blockage_fraction: f64,
    /// Added bed/bank critical shear stress `delta tau_c` (Pa) at full state.
    pub max_delta_tau_c_pa: f64,
    /// Active sediment resuspension rate (kg/m²/s) at full state.
    pub max_sediment_kick_kg_m2_s: f64,
    /// Maximum fine-silt trapping fraction (`0..1`) at full `SubmergedMat` state when flow is slow.
    pub max_silt_trap_efficiency: f64,
    /// Surface light-shading fraction (`0..1`) at full `FloatingMat` state.
    pub max_surface_shade_fraction: f64,
    /// Carbonaceous BOD mass per unit area (`g O2 / m²`, numerically equal to `mg/L` in 1 m depth)
    /// released if full biomass (`state == 1.0`) decays in place after chemical herbicide spraying (ref:chapra1997).
    pub full_biomass_bod_g_m2: f64,
    /// Continuous inundated leaf-litter / root-zone benthic oxygen demand at 20 °C (`g O2 / m² / day`,
    /// `#278`, `ref:chapra2008qual2k`, `ref:guimaraes2000`).
    pub litter_sod_g_o2_m2_day: f64,
    /// Flow-relative Selective Tidal Stream Transport (STST) vertical swim velocity (m/s):
    /// `> 0` swims upward on flood tide (landward retention/spawning), `< 0` swims upward on ebb tide
    /// (seaward outmigration), settling `-|v|` toward the bed on the opposing tide (`#276`).
    pub stst_swim_speed_m_s: f64,
    /// Optional calendar month window `(start_month, end_month)` in `1..=12` gating seasonal STST migration.
    pub stst_months: Option<(u8, u8)>,
    /// Minimum spring-neap alignment index `[-1.0, 1.0]` required to trigger lunar STST (`-1.0` = all phases).
    pub stst_spring_tide_min: f64,
}

impl NicheEnvelope {
    fn submerged_default() -> Self {
        Self {
            kind: ArchetypeKind::SubmergedMat,
            temp_min_c: 15.0,
            temp_max_c: 32.0,
            salinity_cap_psu: 3.5,
            light_min_fraction: 0.10,
            max_velocity_m_s: 1.20,
            max_depth_m: 6.0,
            frost_kill_air_temp_c: -50.0,
            active_hours: (0.0, 24.0),
            growth_rate: 0.012,
            senescence_rate_per_day: 0.008,
            scour_rate_per_day: 1.60,
            salinity_mortality_per_day: 0.25,
            max_delta_manning_n: 0.045,
            max_blockage_fraction: 0.35,
            max_delta_tau_c_pa: 2.5,
            max_sediment_kick_kg_m2_s: 0.0,
            max_silt_trap_efficiency: 0.80,
            max_surface_shade_fraction: 0.0,
            full_biomass_bod_g_m2: 8.0,
            litter_sod_g_o2_m2_day: 0.0,
            stst_swim_speed_m_s: 0.0,
            stst_months: None,
            stst_spring_tide_min: -1.0,
        }
    }

    fn floating_default() -> Self {
        Self {
            kind: ArchetypeKind::FloatingMat,
            temp_min_c: 16.0,
            temp_max_c: 35.0,
            salinity_cap_psu: 2.0,
            light_min_fraction: 0.0,
            max_velocity_m_s: 0.95,
            max_depth_m: f64::INFINITY,
            frost_kill_air_temp_c: 0.0,
            active_hours: (0.0, 24.0),
            growth_rate: 0.015,
            senescence_rate_per_day: 0.010,
            scour_rate_per_day: 1.40,
            salinity_mortality_per_day: 0.45,
            max_delta_manning_n: 0.015,
            max_blockage_fraction: 0.18,
            max_delta_tau_c_pa: 0.0,
            max_sediment_kick_kg_m2_s: 0.0,
            max_silt_trap_efficiency: 0.15,
            max_surface_shade_fraction: 0.88,
            full_biomass_bod_g_m2: 10.0,
            litter_sod_g_o2_m2_day: 0.0,
            stst_swim_speed_m_s: 0.0,
            stst_months: None,
            stst_spring_tide_min: -1.0,
        }
    }

    /// Sensible default envelope for `kind`, ready to be customized from regional TOML/JSON data.
    #[must_use]
    pub fn default_for(kind: ArchetypeKind) -> Self {
        match kind {
            ArchetypeKind::SubmergedMat => Self::submerged_default(),
            ArchetypeKind::FloatingMat => Self::floating_default(),
            ArchetypeKind::BankLocker => Self {
                kind,
                temp_min_c: 8.0,
                temp_max_c: 38.0,
                salinity_cap_psu: 12.0,
                max_velocity_m_s: 3.20,
                max_depth_m: f64::INFINITY,
                growth_rate: 0.004,
                senescence_rate_per_day: 0.001,
                scour_rate_per_day: 0.40,
                salinity_mortality_per_day: 0.10,
                max_delta_manning_n: 0.020,
                max_blockage_fraction: 0.15,
                max_delta_tau_c_pa: 120.0,
                max_silt_trap_efficiency: 0.30,
                max_surface_shade_fraction: 0.10,
                full_biomass_bod_g_m2: 4.0,
                ..Self::submerged_default()
            },
            ArchetypeKind::PorousDam => Self {
                kind,
                temp_min_c: 1.0,
                temp_max_c: 35.0,
                salinity_cap_psu: 5.0,
                light_min_fraction: 0.0,
                max_velocity_m_s: 1.35,
                max_depth_m: 1.50,
                growth_rate: 0.060,
                senescence_rate_per_day: 0.002,
                scour_rate_per_day: 2.50,
                salinity_mortality_per_day: 0.20,
                max_delta_manning_n: 0.090,
                max_blockage_fraction: 0.55,
                max_delta_tau_c_pa: 18.0,
                max_silt_trap_efficiency: 0.65,
                full_biomass_bod_g_m2: 0.0,
                ..Self::submerged_default()
            },
            ArchetypeKind::MobileDisturber => Self {
                kind,
                temp_min_c: 32.0,
                temp_max_c: 55.0,
                salinity_cap_psu: 35.0,
                light_min_fraction: 0.0,
                max_velocity_m_s: 1.20,
                max_depth_m: 1.60,
                active_hours: (12.0, 17.5),
                growth_rate: 1.0,
                senescence_rate_per_day: 1.0,
                scour_rate_per_day: 1.0,
                salinity_mortality_per_day: 0.0,
                max_delta_manning_n: 0.085,
                max_blockage_fraction: 0.40,
                max_delta_tau_c_pa: 0.0,
                max_sediment_kick_kg_m2_s: 0.0020,
                max_silt_trap_efficiency: 0.0,
                full_biomass_bod_g_m2: 0.0,
                ..Self::submerged_default()
            },
        }
    }
}

/// Rolling environmental conditions read from a hydrodynamic block on the slow clock.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct WaterEnvironment {
    /// Rolling mean water temperature, °C.
    pub water_temp_c: f64,
    /// Rolling mean practical salinity, psu.
    pub salinity_psu: f64,
    /// Rolling mean current speed magnitude, m/s.
    pub velocity_m_s: f64,
    /// Rolling mean water depth, m.
    pub depth_m: f64,
    /// Ambient incoming suspended-sediment concentration, kg/m³.
    pub ssc_kg_m3: f64,
    /// Daily minimum air temperature, °C (for surface frost mortality).
    pub air_temp_min_c: f64,
    /// Daily maximum / afternoon air temperature, °C (for thermal wading triggers).
    pub air_temp_max_c: f64,
    /// Optional local solar hour (`0.0..24.0`) for resolving diurnal `MobileDisturber` pulses;
    /// `None` uses the active window's daily duty fraction.
    pub hour_of_day: Option<f64>,
    /// Calendar day of year (`1..=366`) for seasonal management permit windows.
    pub day_of_year: u16,
    /// Nutrient enrichment multiplier (`>= 0`, `1.0` baseline; models marine-derived
    /// nitrogen return accelerating riparian `BankLocker` colonization).
    pub nutrient_multiplier: f64,
    /// Optional explicit calendar month (`1..=12`); derived from `day_of_year` when `None`.
    pub month: Option<u8>,
    /// Hemisphere selector for [`Season`] (`false` = northern/boreal, `true` = southern/austral).
    pub southern_hemisphere: bool,
    /// Optional normalized synodic lunar phase in `[0.0, 1.0)` (`0.0` new moon, `0.5` full moon);
    /// derived from `utc_timestamp_s` when `None`.
    pub lunar_phase: Option<f64>,
    /// Optional Unix timestamp (s UTC) for astronomical lunar-phase and solar evaluation.
    pub utc_timestamp_s: Option<f64>,
    /// Flow-relative tidal direction flag (`Some(true)` = flood tide, `Some(false)` = ebb tide)
    /// for Selective Tidal Stream Transport (`#276`).
    pub is_flood_tide: Option<bool>,
    /// Peak bed shear stress over the slow-clock window, Pa (`#294`).
    pub peak_bed_shear_pa: f64,
    /// Whether bed grains mobilized above Shields critical threshold during the window (`#294`).
    pub shields_mobilized: bool,
    /// Cumulative intertidal air-exposure hours over the trailing 24 hours (`0..=24`, `#294`, `#296`).
    pub air_exposure_hours_24h: f64,
    /// Continuous floodplain/wetland inundation duration, days (`#294`).
    pub continuous_inundation_days: f64,
    /// Ambient dissolved oxygen concentration, mg/L (`#294`).
    pub do_mg_l: f64,
    /// Macro-climatic background SST anomaly index (e.g. CPC ENSO `ONI`, °C; `#294`, `ref:cpc_enso`).
    pub climate_oni_c: f64,
    /// Normalized coastal upwelling / marine forage anomaly (`-2.0..+2.0`, `0.0` neutral; `#294`).
    pub upwelling_anomaly: f64,
    /// Multi-year watershed discharge percentile (`0.0..=1.0`, `0.5` median; `#294`).
    pub flow_percentile_365d: f64,
}

impl Default for WaterEnvironment {
    fn default() -> Self {
        Self {
            water_temp_c: 20.0,
            salinity_psu: 0.1,
            velocity_m_s: 0.35,
            depth_m: 2.0,
            ssc_kg_m3: 0.04,
            air_temp_min_c: 12.0,
            air_temp_max_c: 26.0,
            hour_of_day: None,
            day_of_year: 180,
            nutrient_multiplier: 1.0,
            month: None,
            southern_hemisphere: false,
            lunar_phase: None,
            utc_timestamp_s: None,
            is_flood_tide: None,
            peak_bed_shear_pa: 0.0,
            shields_mobilized: false,
            air_exposure_hours_24h: 0.0,
            continuous_inundation_days: 0.0,
            do_mg_l: 8.0,
            climate_oni_c: 0.0,
            upwelling_anomaly: 0.0,
            flow_percentile_365d: 0.5,
        }
    }
}

impl WaterEnvironment {
    /// Resolved calendar month (`1..=12`).
    #[must_use]
    pub fn resolved_month(&self) -> u8 {
        self.month.map_or_else(
            || month_from_day_of_year(self.day_of_year),
            |m| m.clamp(1, 12),
        )
    }

    /// Resolved meteorological/ecological [`Season`].
    #[must_use]
    pub fn season(&self) -> Season {
        Season::from_month(self.resolved_month(), self.southern_hemisphere)
    }

    /// Resolved synodic lunar phase in `[0.0, 1.0)`, if either `lunar_phase` or `utc_timestamp_s` is provided.
    #[must_use]
    pub fn resolved_lunar_phase(&self) -> Option<f64> {
        self.lunar_phase
            .map(|p| p.rem_euclid(1.0))
            .or_else(|| self.utc_timestamp_s.map(lunar_phase_from_utc))
    }

    /// Resolved fortnightly spring-neap index in `[-1.0, 1.0]` (`+1` new/full spring, `-1` quarter neap).
    #[must_use]
    pub fn resolved_spring_neap_index(&self) -> f64 {
        self.resolved_lunar_phase().map_or(0.0, spring_neap_index)
    }
}

/// Pure physical modifiers returned by the biology side-car to the hydrodynamic/quality block.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PhysicalModifiers {
    /// Added Manning roughness `delta n >= 0`, s/m^(1/3).
    pub delta_manning_n: f64,
    /// Cross-sectional blockage fraction `delta A / A` in `[0, MAX_BIO_BLOCKAGE_FRACTION]`.
    pub delta_area_fraction: f64,
    /// Added bed and bank critical shear stress `delta tau_c >= 0`, Pa.
    pub delta_critical_shear_pa: f64,
    /// Active sediment resuspension flux `>= 0`, kg/m²/s.
    pub sediment_kick_kg_m2_s: f64,
    /// Fraction of fine suspended sediment trapped by mats (`0..1`), reducing effective turbidity.
    pub silt_trap_efficiency: f64,
    /// Effective bed-light fraction `I_bed / I_0` (`0..1`) after silt-trapping feedback and surface shade.
    pub effective_bed_light_fraction: f64,
    /// Acute carbonaceous BOD pulse (`mg O2 / L`) injected into the block's dissolved-oxygen
    /// budget on this tick (`> 0` only when `ClearingMethod::Chemical` executes).
    pub bod_pulse_mg_l: f64,
    /// Whether a human maintenance clearing event executed on this slow-clock tick.
    pub cleared_this_tick: bool,
    /// Continuous inundated leaf-litter / benthic oxygen demand (`mg O2 / L / day`, `#278`).
    pub benthic_do_demand_mg_l_day: f64,
    /// Flow-relative vertical migration velocity (`m/s`, `#276`) gated by season, month,
    /// lunar spring-neap cycle, diurnal solar window, and flood/ebb tidal direction.
    pub vertical_migration_m_s: f64,
    /// Post-scour clean spawning-gravel / flushed-fines state (`0.0..=1.0`, `#294`).
    pub clean_spawning_gravel_state: f64,
    /// Days elapsed since the last bed-mobilizing flood scour (`f64::INFINITY` before any scour, `#294`).
    pub days_since_scour: f64,
    /// Late-season incubation / redd scour mortality hazard (`0.0..=1.0`, `#294`).
    pub redd_scour_hazard: f64,
    /// Floodplain residence zooplankton prey-export pulse (`0.0..=1.0`, peaks around 14–21 d, `#294`).
    pub floodplain_zooplankton_pulse: f64,
    /// Warm long-inundation hypoxic / methylation regime indicator (`0.0..=1.0`, `#294`, `#278`).
    pub anoxic_hypoxia_regime: f64,
    /// Macro-climatic ocean/watershed regime condition multiplier (`0.25..=1.75`, `#294`, `ref:cpc_enso`).
    pub climate_condition_multiplier: f64,
}

/// How human maintenance clears biological channel choking (#276).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ClearingMethod {
    /// Mechanical dredging, weed harvesting, or jam removal: removes biomass from the water
    /// with zero in-stream decay BOD pulse.
    Mechanical,
    /// Chemical herbicide spraying: kills live mats in place, resetting drag/blockage while
    /// dumping the dead organic biomass as an acute BOD pulse into dissolved oxygen (ref:chapra1997).
    Chemical,
}

/// Human maintenance trigger ("People Clear Things" + "Lazy Manager" delay, #276).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ManagementPolicy {
    /// Blockage fraction (`delta A / A`) above which the channel is considered choked.
    pub choke_threshold_fraction: f64,
    /// Consecutive choked days required before crews clear the channel (budget & permit lag).
    pub intervention_lag_days: f64,
    /// Optional permitted calendar day-of-year window `(start_doy, end_doy)` inclusive
    /// (e.g. `(180, 305)` when winter/spring salmon migration prohibits in-channel work).
    pub permitted_days_of_year: Option<(u16, u16)>,
    /// Remaining fractional biomass/propagule state (`0..1`) left after clearing.
    pub residual_fraction: f64,
    /// Mechanical removal vs. in-place chemical herbicide treatment.
    pub method: ClearingMethod,
}

impl ManagementPolicy {
    /// Whether `day_of_year` lies inside the permitted work window.
    #[must_use]
    pub fn is_permitted(&self, day_of_year: u16) -> bool {
        match self.permitted_days_of_year {
            None => true,
            Some((start, end)) if start <= end => day_of_year >= start && day_of_year <= end,
            Some((start, end)) => day_of_year >= start || day_of_year <= end,
        }
    }
}

/// One stateful archetype population or behavioral agent inside a block's `SideCar`.
#[derive(Debug, Clone, PartialEq)]
pub struct ArchetypeSlot {
    /// Identifier from the region's roster (data label only; unused by the math).
    pub id: String,
    /// Physical niche and effect envelope.
    pub envelope: NicheEnvelope,
    /// Normalized cumulative biomass or construction state in `0.0..=1.0`
    /// (ignored for pure threshold `MobileDisturber`, which computes instantaneous activity).
    pub state: f64,
}

impl ArchetypeSlot {
    #[must_use]
    pub fn new(id: impl Into<String>, envelope: NicheEnvelope, initial_state: f64) -> Self {
        Self {
            id: id.into(),
            envelope,
            state: initial_state.clamp(0.0, 1.0),
        }
    }

    fn mobile_activity(&self, env: &WaterEnvironment) -> f64 {
        let e = &self.envelope;
        if env.air_temp_max_c < e.temp_min_c
            || env.air_temp_max_c > e.temp_max_c
            || env.depth_m > e.max_depth_m
            || env.velocity_m_s > e.max_velocity_m_s
            || env.salinity_psu > e.salinity_cap_psu
        {
            return 0.0;
        }
        let (h0, h1) = e.active_hours;
        let span = (h1 - h0).clamp(0.0, 24.0);
        match env.hour_of_day {
            Some(hr) => {
                let h_mod = hr.rem_euclid(24.0);
                if h0 <= h1 {
                    if h_mod >= h0 && h_mod <= h1 {
                        1.0
                    } else {
                        0.0
                    }
                } else if h_mod >= h0 || h_mod <= h1 {
                    1.0
                } else {
                    0.0
                }
            }
            None => (span / 24.0).clamp(0.0, 1.0),
        }
    }

    #[must_use]
    pub fn effective_level(&self, env: &WaterEnvironment) -> f64 {
        match self.envelope.kind {
            ArchetypeKind::MobileDisturber => self.mobile_activity(env),
            _ => self.state.clamp(0.0, 1.0),
        }
    }
}

/// Pluggable slow-clock biogeomorphology side-car for a channel, reach or wetland block (#276, #294).
#[derive(Debug, Clone, PartialEq)]
pub struct SideCar {
    pub slots: Vec<ArchetypeSlot>,
    pub management: Option<ManagementPolicy>,
    pub kd_water_per_m: f64,
    pub kd_ssc_m2_per_kg: f64,
    /// Critical bed-scour shear stress (Pa) resetting rooted macrophytes and flushing spawning gravel (`#294`).
    pub tau_scour_pa: f64,
    /// Optional month window `(start_month, end_month)` during which bed scour harms incubating redds/eggs (`#294`).
    pub vulnerable_redd_months: Option<(u8, u8)>,
    choked_days_accumulated: f64,
    clean_gravel_state: f64,
    days_since_scour: f64,
    redd_scour_hazard: f64,
}

impl SideCar {
    #[must_use]
    pub fn new(slots: Vec<ArchetypeSlot>, management: Option<ManagementPolicy>) -> Self {
        Self {
            slots,
            management,
            kd_water_per_m: DEFAULT_KD_WATER_PER_M,
            kd_ssc_m2_per_kg: DEFAULT_KD_SSC_M2_PER_KG,
            tau_scour_pa: 12.0,
            vulnerable_redd_months: None,
            choked_days_accumulated: 0.0,
            clean_gravel_state: 0.25,
            days_since_scour: f64::INFINITY,
            redd_scour_hazard: 0.0,
        }
    }

    #[must_use]
    pub fn clean_spawning_gravel(&self) -> f64 {
        self.clean_gravel_state
    }

    #[must_use]
    pub fn days_since_scour(&self) -> f64 {
        self.days_since_scour
    }

    #[must_use]
    pub fn choked_days(&self) -> f64 {
        self.choked_days_accumulated
    }

    /// Pure read-only evaluation of current physical modifiers for `env` without mutating state.
    #[must_use]
    pub fn evaluate(&self, env: &WaterEnvironment) -> PhysicalModifiers {
        self.modifiers_with_pulse(env, 0.0, false)
    }

    #[allow(clippy::too_many_lines)]
    fn modifiers_with_pulse(
        &self,
        env: &WaterEnvironment,
        bod_pulse_mg_l: f64,
        cleared_this_tick: bool,
    ) -> PhysicalModifiers {
        let mut delta_n = 0.0;
        let mut blockage = 0.0;
        let mut delta_tau_c = 0.0;
        let mut kick = 0.0;
        let mut trap_unclamped = 0.0;
        let mut shade_unclamped = 0.0;
        let mut areal_sod_g_m2_day = 0.0;
        let mut stst_vel = 0.0;
        let month = env.resolved_month();
        let sn_idx = env.resolved_spring_neap_index();
        // Spring-neap turbidity modulation: neap tide (-1) promotes fine settling clarity,
        // spring tide (+1) reduces passive mat trapping slightly under stronger tidal excursion.
        let neap_clarity_factor = (1.0 - 0.15 * sn_idx).clamp(0.75, 1.25);

        for slot in &self.slots {
            let lvl = slot.effective_level(env);
            if lvl <= 0.0 {
                continue;
            }
            let e = &slot.envelope;
            delta_n += lvl * e.max_delta_manning_n;
            blockage += lvl * e.max_blockage_fraction;
            delta_tau_c += lvl * e.max_delta_tau_c_pa;
            kick += lvl * e.max_sediment_kick_kg_m2_s;
            shade_unclamped += lvl * e.max_surface_shade_fraction;

            if e.max_silt_trap_efficiency > 0.0 {
                let calm_factor =
                    (1.0 - env.velocity_m_s / e.max_velocity_m_s.max(0.05)).clamp(0.0, 1.0);
                trap_unclamped +=
                    lvl * e.max_silt_trap_efficiency * calm_factor * neap_clarity_factor;
            }
            if e.litter_sod_g_o2_m2_day > 0.0 && env.depth_m > 0.05 {
                let temp_factor = crate::fate::arrhenius(1.0, 1.065, env.water_temp_c);
                areal_sod_g_m2_day += lvl * e.litter_sod_g_o2_m2_day * temp_factor;
            }
            if e.stst_swim_speed_m_s.abs() > 0.0 {
                let in_month = match e.stst_months {
                    None => true,
                    Some((m0, m1)) if m0 <= m1 => month >= m0 && month <= m1,
                    Some((m0, m1)) => month >= m0 || month <= m1,
                };
                let in_lunar = sn_idx >= e.stst_spring_tide_min;
                let (h0, h1) = e.active_hours;
                let in_hour = match env.hour_of_day {
                    None => true,
                    Some(hr) => {
                        let hm = hr.rem_euclid(24.0);
                        if h0 <= h1 {
                            hm >= h0 && hm <= h1
                        } else {
                            hm >= h0 || hm <= h1
                        }
                    }
                };
                if in_month && in_lunar && in_hour {
                    if let Some(is_flood) = env.is_flood_tide {
                        let wants_flood = e.stst_swim_speed_m_s > 0.0;
                        let speed = e.stst_swim_speed_m_s.abs() * lvl;
                        stst_vel += if is_flood == wants_flood {
                            speed
                        } else {
                            -speed
                        };
                    }
                }
            }
        }

        let silt_trap = trap_unclamped.clamp(0.0, 0.95);
        let shade = shade_unclamped.clamp(0.0, 0.98);
        let effective_ssc = env.ssc_kg_m3.max(0.0) * (1.0 - silt_trap);
        let bed_light = bed_light_fraction(
            env.depth_m,
            effective_ssc,
            shade,
            self.kd_water_per_m,
            self.kd_ssc_m2_per_kg,
        );

        let inund = env.continuous_inundation_days.max(0.0);
        let zoop_pulse = if inund <= 3.0 {
            0.0
        } else if inund <= 21.0 {
            ((-((inund - 17.5) / 6.0).powi(2)).exp()).clamp(0.0, 1.0)
        } else {
            ((-((inund - 21.0) / 14.0)).exp()).clamp(0.0, 1.0)
        };
        let anoxic_regime = if inund >= 35.0 && (env.water_temp_c >= 16.0 || env.do_mg_l < 2.5) {
            (((inund - 35.0) / 15.0).clamp(0.2, 1.0)
                * ((2.5 - env.do_mg_l).max(0.2) / 2.5).clamp(0.3, 1.0))
            .clamp(0.0, 1.0)
        } else {
            0.0
        };
        // Macro-climate forage/survival baseline multiplier from CPC ONI, coastal upwelling, and 365-d flow percentile (#294).
        let climate_mult = (1.0 - 0.14 * env.climate_oni_c
            + 0.12 * env.upwelling_anomaly
            + 0.20 * (env.flow_percentile_365d.clamp(0.0, 1.0) - 0.5))
            .clamp(0.25, 1.75);

        PhysicalModifiers {
            delta_manning_n: delta_n.max(0.0),
            delta_area_fraction: blockage.clamp(0.0, MAX_BIO_BLOCKAGE_FRACTION),
            delta_critical_shear_pa: delta_tau_c.max(0.0),
            sediment_kick_kg_m2_s: kick.max(0.0),
            silt_trap_efficiency: silt_trap,
            effective_bed_light_fraction: bed_light,
            bod_pulse_mg_l: bod_pulse_mg_l.max(0.0),
            cleared_this_tick,
            benthic_do_demand_mg_l_day: areal_sod_g_m2_day
                / env.depth_m.max(MIN_BOD_MIXING_DEPTH_M),
            vertical_migration_m_s: stst_vel,
            clean_spawning_gravel_state: self.clean_gravel_state,
            days_since_scour: self.days_since_scour,
            redd_scour_hazard: self.redd_scour_hazard,
            floodplain_zooplankton_pulse: zoop_pulse,
            anoxic_hypoxia_regime: anoxic_regime,
            climate_condition_multiplier: climate_mult,
        }
    }

    fn tick_slot(slot: &mut ArchetypeSlot, env: &WaterEnvironment, bed_light: f64, dt: f64) {
        let e = &slot.envelope;
        if e.kind == ArchetypeKind::MobileDisturber {
            slot.state = slot.mobile_activity(env);
            return;
        }
        let mut s = slot.state.clamp(0.0, 1.0);

        if e.kind == ArchetypeKind::SubmergedMat && env.air_exposure_hours_24h > 3.0 {
            let desiccation = ((env.air_exposure_hours_24h - 3.0) / 6.0).clamp(0.2, 3.0);
            slot.state = (s * (-1.8 * desiccation * dt).exp()).clamp(0.0, 1.0);
            return;
        }
        if e.kind == ArchetypeKind::FloatingMat && env.air_temp_min_c < e.frost_kill_air_temp_c {
            let frost_severity = (e.frost_kill_air_temp_c - env.air_temp_min_c).max(0.5);
            slot.state = (s * (-2.5 * frost_severity * dt).exp()).clamp(0.0, 1.0);
            return;
        }
        if env.velocity_m_s > e.max_velocity_m_s {
            let excess = (env.velocity_m_s - e.max_velocity_m_s) / e.max_velocity_m_s.max(0.10);
            slot.state =
                (s * (-e.scour_rate_per_day * (1.0 + 2.0 * excess) * dt).exp()).clamp(0.0, 1.0);
            return;
        }
        if env.salinity_psu > e.salinity_cap_psu {
            let excess_s = (env.salinity_psu - e.salinity_cap_psu).max(0.2);
            slot.state =
                (s * (-e.salinity_mortality_per_day * excess_s * dt).exp()).clamp(0.0, 1.0);
            return;
        }

        let in_temp = env.water_temp_c > e.temp_min_c && env.water_temp_c <= e.temp_max_c;
        let in_depth = env.depth_m <= e.max_depth_m;
        let nut = env.nutrient_multiplier.max(0.0);
        match e.kind {
            ArchetypeKind::SubmergedMat
                if in_temp && in_depth && bed_light >= e.light_min_fraction =>
            {
                let gdd = (env.water_temp_c - e.temp_min_c) * dt;
                let lf = ((bed_light - e.light_min_fraction)
                    / 0.35_f64.max(e.light_min_fraction + 0.05))
                .clamp(0.15, 1.0);
                let k_dt = (e.growth_rate * gdd * lf).max(0.0);
                s -= (1.0 - s) * (-k_dt).exp_m1();
            }
            ArchetypeKind::FloatingMat if in_temp => {
                let k_dt = (e.growth_rate * (env.water_temp_c - e.temp_min_c) * dt).max(0.0);
                s -= (1.0 - s) * (-k_dt).exp_m1();
            }
            ArchetypeKind::BankLocker if in_temp => {
                let k_dt = (e.growth_rate * nut * (env.water_temp_c - e.temp_min_c) * dt).max(0.0);
                s -= (1.0 - s) * (-k_dt).exp_m1();
            }
            ArchetypeKind::PorousDam
                if in_temp && in_depth && env.velocity_m_s <= 0.65 * e.max_velocity_m_s =>
            {
                let k_dt = (e.growth_rate * dt).max(0.0);
                s -= (1.0 - s) * (-k_dt).exp_m1();
            }
            _ => {
                s *= (-e.senescence_rate_per_day * dt).exp();
            }
        }
        slot.state = s.clamp(0.0, 1.0);
    }

    fn apply_management(&mut self, env: &WaterEnvironment, blockage: f64, dt: f64) -> (f64, bool) {
        let Some(policy) = self.management else {
            return (0.0, false);
        };
        if blockage >= policy.choke_threshold_fraction {
            self.choked_days_accumulated += dt;
        } else {
            self.choked_days_accumulated = 0.0;
        }
        if self.choked_days_accumulated < policy.intervention_lag_days
            || !policy.is_permitted(env.day_of_year)
        {
            return (0.0, false);
        }
        let rem = policy.residual_fraction.clamp(0.0, 1.0);
        let mut areal_bod_g_m2 = 0.0;
        for slot in &mut self.slots {
            if matches!(
                slot.envelope.kind,
                ArchetypeKind::SubmergedMat | ArchetypeKind::FloatingMat | ArchetypeKind::PorousDam
            ) {
                let after = slot.state.min(rem);
                areal_bod_g_m2 +=
                    (slot.state - after).max(0.0) * slot.envelope.full_biomass_bod_g_m2;
                slot.state = after;
            }
        }
        let bod_pulse = if policy.method == ClearingMethod::Chemical {
            areal_bod_g_m2 / env.depth_m.max(MIN_BOD_MIXING_DEPTH_M)
        } else {
            0.0
        };
        self.choked_days_accumulated = 0.0;
        (bod_pulse, true)
    }

    /// Advance cumulative biomass/structure states on the slow clock by `dt_days` (> 0)
    /// and apply human management clearing overrides if triggered.
    pub fn tick_slow_clock(&mut self, env: &WaterEnvironment, dt_days: f64) -> PhysicalModifiers {
        let dt = dt_days.max(0.0);
        if dt == 0.0 {
            return self.evaluate(env);
        }
        let scoured = env.shields_mobilized
            || (self.tau_scour_pa > 0.0 && env.peak_bed_shear_pa > self.tau_scour_pa);
        if scoured {
            self.clean_gravel_state = 1.0;
            self.days_since_scour = 0.0;
            for slot in &mut self.slots {
                if matches!(
                    slot.envelope.kind,
                    ArchetypeKind::SubmergedMat | ArchetypeKind::PorousDam
                ) {
                    slot.state = slot.state.min(0.05);
                }
            }
            let m = env.resolved_month();
            let in_redd_window = match self.vulnerable_redd_months {
                None => false,
                Some((m0, m1)) if m0 <= m1 => m >= m0 && m <= m1,
                Some((m0, m1)) => m >= m0 || m <= m1,
            };
            if in_redd_window {
                self.redd_scour_hazard = 1.0;
            }
        } else {
            if self.days_since_scour.is_finite() {
                self.days_since_scour += dt;
            }
            // Washload fine re-infiltration slowly degrades clean spawning gravel after scour (#294).
            let fine_clog_rate = 0.008 + 0.18 * env.ssc_kg_m3.max(0.0);
            self.clean_gravel_state =
                (self.clean_gravel_state * (-fine_clog_rate * dt).exp()).clamp(0.05, 1.0);
            self.redd_scour_hazard = (self.redd_scour_hazard * (-0.07 * dt).exp()).clamp(0.0, 1.0);
        }

        let bed_light = self.evaluate(env).effective_bed_light_fraction;
        for slot in &mut self.slots {
            if !(scoured
                && matches!(
                    slot.envelope.kind,
                    ArchetypeKind::SubmergedMat | ArchetypeKind::PorousDam
                ))
            {
                Self::tick_slot(slot, env, bed_light, dt);
            }
        }
        let mid_blockage = self.evaluate(env).delta_area_fraction;
        let (bod_pulse, cleared) = self.apply_management(env, mid_blockage, dt);
        self.modifiers_with_pulse(env, bod_pulse, cleared)
    }
}

/// Generic two-compartment biokinetic benthic filter-feeder parameters (`#294`, `#228`,
/// `ref:presser2013se`, `ref:chapra1997`): species- and place-blind.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct BenthicFilterParams {
    /// Dry-tissue standing biomass density on the bed, `g dry / m²`.
    pub biomass_g_dry_m2: f64,
    /// Specific clearance (pumping) rate at 20 °C, `m³ / (g dry · day)`.
    pub clearance_m3_g_day_20c: f64,
    /// Lower osmotic valve-open salinity threshold, `psu`.
    pub salinity_min_psu: f64,
    /// Upper osmotic valve-open salinity threshold, `psu`.
    pub salinity_max_psu: f64,
    /// Suspended-solids threshold (`mg/L`) above which excess solids are rejected as pseudofeces.
    pub pseudofeces_ssc_mg_l: f64,
    /// Hypoxia valve-closure threshold, `mg O2 / L`.
    pub hypoxia_do_mg_l: f64,
    /// Dissolved uptake rate constant `k_u` at 20 °C, `L / (g dry · day)`.
    pub ku_l_g_day_20c: f64,
    /// Dietary assimilation efficiency `AE` (`0..1`) on filtered particulate-bound contaminant.
    pub assimilation_efficiency: f64,
    /// Specific ingestion rate `IR` on filtered food/particles, `g particles / (g dry · day)`.
    pub ingestion_g_g_day_20c: f64,
    /// Physiological efflux / depuration rate constant `k_e` at 20 °C, `1 / day`.
    pub ke_per_day_20c: f64,
    /// Arrhenius temperature factor `theta` (`k(T) = k20 * theta^(T - 20)`).
    pub theta: f64,
    /// Optional seasonal somatic growth-dilution rate `g_som` (`1 / day`, default `0.0`).
    pub somatic_growth_per_day: f64,
}

/// Result of advancing a benthic filter-feeder bed over `dt_days`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct BenthicFilterStep {
    /// Updated dry-tissue contaminant concentration (`µg/g dry` = `mg/kg dry`).
    pub tissue_ug_g_dry: f64,
    /// Fraction of overlying water column cleared over `dt_days` (`0..1`).
    pub water_filtered_fraction: f64,
    /// Valve-open active pumping fraction (`0..1`).
    pub valve_open_fraction: f64,
    /// Temperature-adjusted depuration half-life `ln(2) / k_e(T)`, days ("how long it hangs on").
    pub depuration_half_life_days: f64,
    /// Clean-water days required to depurate below `criterion_ug_g_dry` (`0.0` if already below).
    pub days_to_clear_criterion: f64,
    /// Biodeposit flux (feces + pseudofeces) transferred to local bed sediment, `g / (m² · day)`.
    pub biodeposit_g_m2_day: f64,
}

/// Exact exponential two-compartment biokinetic uptake and depuration step for any
/// benthic filter feeder (`ref:presser2013se`, `ref:chapra1997`).
#[must_use]
#[allow(clippy::too_many_arguments)]
pub fn step_benthic_filter(
    tissue_ug_g_dry: f64,
    dissolved_ug_l: f64,
    particulate_ug_g: f64,
    water_temp_c: f64,
    salinity_psu: f64,
    ssc_mg_l: f64,
    do_mg_l: f64,
    depth_m: f64,
    air_exposure_hours_24h: f64,
    criterion_ug_g_dry: f64,
    params: &BenthicFilterParams,
    dt_days: f64,
) -> BenthicFilterStep {
    let theta = if params.theta > 0.5 {
        params.theta
    } else {
        1.05
    };
    let tf = crate::fate::arrhenius(1.0, theta, water_temp_c);
    let ke = (params.ke_per_day_20c.max(1e-5)) * tf;
    let g_som = params.somatic_growth_per_day.max(0.0);
    let k_eff = ke + g_som;
    let half_life = std::f64::consts::LN_2 / k_eff;

    let submergence = (1.0 - air_exposure_hours_24h.clamp(0.0, 24.0) / 24.0).clamp(0.0, 1.0);
    let sal_gate = if salinity_psu < params.salinity_min_psu {
        ((salinity_psu - (params.salinity_min_psu - 2.0)) / 2.0).clamp(0.0, 1.0)
    } else if salinity_psu > params.salinity_max_psu {
        (((params.salinity_max_psu + 4.0) - salinity_psu) / 4.0).clamp(0.0, 1.0)
    } else {
        1.0
    };
    let do_gate = if do_mg_l >= params.hypoxia_do_mg_l {
        1.0
    } else {
        (do_mg_l / params.hypoxia_do_mg_l.max(0.5)).clamp(0.0, 1.0)
    };
    let phi_open = (submergence * sal_gate * do_gate).clamp(0.0, 1.0);

    let cr_areal =
        params.biomass_g_dry_m2.max(0.0) * params.clearance_m3_g_day_20c.max(0.0) * tf * phi_open;
    let h = depth_m.max(0.20);
    let dt = dt_days.max(0.0);
    let filtered_frac = if dt > 0.0 {
        1.0 - (-(cr_areal / h) * dt).exp()
    } else {
        0.0
    };

    // Above pseudofeces_ssc_mg_l, excess suspended mud is rejected into pseudofeces rather than ingested.
    let ssc = ssc_mg_l.max(0.0);
    let ingest_throttle = if params.pseudofeces_ssc_mg_l > 0.0 && ssc > params.pseudofeces_ssc_mg_l
    {
        (params.pseudofeces_ssc_mg_l / ssc).clamp(0.10, 1.0)
    } else {
        1.0
    };
    let ku = params.ku_l_g_day_20c.max(0.0) * tf;
    let ir = params.ingestion_g_g_day_20c.max(0.0) * tf * ingest_throttle;
    let ae = params.assimilation_efficiency.clamp(0.0, 1.0);
    let influx = phi_open * (ku * dissolved_ug_l.max(0.0) + ae * ir * particulate_ug_g.max(0.0));

    let c0 = tissue_ug_g_dry.max(0.0);
    let c_new = if dt > 0.0 {
        let decay = (-k_eff * dt).exp();
        let c_ss = influx / k_eff;
        (c_ss + (c0 - c_ss) * decay).max(0.0)
    } else {
        c0
    };
    let clear_days = if criterion_ug_g_dry > 0.0 && c_new > criterion_ug_g_dry {
        (c_new / criterion_ug_g_dry).ln() / k_eff
    } else {
        0.0
    };
    // Biodeposit flux: cleared suspended solids (mg/L == g/m³) deposited as feces + pseudofeces.
    let biodeposit = cr_areal * ssc * 0.85;

    BenthicFilterStep {
        tissue_ug_g_dry: c_new,
        water_filtered_fraction: filtered_frac.clamp(0.0, 1.0),
        valve_open_fraction: phi_open,
        depuration_half_life_days: half_life,
        days_to_clear_criterion: clear_days,
        biodeposit_g_m2_day: biodeposit,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn band_scores_and_bloom_gates_match_published_rules() {
        let bands = [
            SuitabilityBand {
                below: 0.5,
                score: 0.4,
                score_in_migration: 0.7,
            },
            SuitabilityBand {
                below: 10.0,
                score: 1.0,
                score_in_migration: 1.0,
            },
            SuitabilityBand {
                below: 99.0,
                score: 0.2,
                score_in_migration: 0.2,
            },
        ];
        let vals = [0.2, 5.0, 20.0, f64::NAN];
        let non_mig = band_scores(&vals, &bands, false).unwrap();
        let mig = band_scores(&vals, &bands, true).unwrap();
        assert_eq!(non_mig[0..3], [0.4, 1.0, 0.2]);
        assert!(non_mig[3].is_nan());
        assert_eq!(mig[0], 0.7);

        let unordered = [bands[1], bands[0]];
        assert!(band_scores(&vals, &unordered, false).is_err());

        assert_eq!(bloom_class(14.0, 0.2, 17.0, 19.0, 2.0), 0);
        assert_eq!(bloom_class(18.0, 0.2, 17.0, 19.0, 2.0), 1);
        assert_eq!(bloom_class(22.0, 0.2, 17.0, 19.0, 2.0), 2);
        assert_eq!(bloom_class(22.0, 5.0, 17.0, 19.0, 2.0), 0);
        assert_eq!(bloom_class(f64::NAN, 0.2, 17.0, 19.0, 2.0), -1);
    }

    #[test]
    fn submerged_mat_self_cleaning_light_feedback_accelerates_growth() {
        // Identical turbid water: a mat that traps silt clears the column and outgrows a non-trapping control.
        let mut env = WaterEnvironment {
            water_temp_c: 23.0,
            salinity_psu: 0.2,
            velocity_m_s: 0.20,
            depth_m: 1.55,
            ssc_kg_m3: 0.080,
            ..Default::default()
        };
        let mut trapping = SideCar::new(
            vec![ArchetypeSlot::new(
                "sav_trap",
                NicheEnvelope::default_for(ArchetypeKind::SubmergedMat),
                0.25,
            )],
            None,
        );
        let mut no_trap_env = NicheEnvelope::default_for(ArchetypeKind::SubmergedMat);
        no_trap_env.max_silt_trap_efficiency = 0.0;
        let mut control = SideCar::new(
            vec![ArchetypeSlot::new("sav_notrap", no_trap_env, 0.25)],
            None,
        );

        for d in 0..45 {
            env.day_of_year = 150 + d;
            trapping.tick_slow_clock(&env, 1.0);
            control.tick_slow_clock(&env, 1.0);
        }
        assert!(
            trapping.slots[0].state > control.slots[0].state + 0.15,
            "silt-trapping light feedback should boost submerged biomass: {} vs {}",
            trapping.slots[0].state,
            control.slots[0].state
        );
        assert!(
            trapping.evaluate(&env).effective_bed_light_fraction
                > control.evaluate(&env).effective_bed_light_fraction
        );
    }

    #[test]
    fn cold_water_dump_induces_coma_while_velocity_scour_evicts_mats() {
        let base_slot = ArchetypeSlot::new(
            "sav",
            NicheEnvelope::default_for(ArchetypeKind::SubmergedMat),
            0.85,
        );
        let mut cold_only = SideCar::new(vec![base_slot.clone()], None);
        let mut flood_scour = SideCar::new(vec![base_slot], None);

        let cold_env = WaterEnvironment {
            water_temp_c: 8.5,
            velocity_m_s: 0.35,
            ..Default::default()
        };
        let scour_env = WaterEnvironment {
            water_temp_c: 8.5,
            velocity_m_s: 1.85,
            ..Default::default()
        };
        for _ in 0..5 {
            cold_only.tick_slow_clock(&cold_env, 1.0);
            flood_scour.tick_slow_clock(&scour_env, 1.0);
        }
        // Cold water alone puts submerged mats in a coma (> 80% still standing after 5 days);
        // high-velocity flood release rips them off the bed (< 1% remaining).
        assert!(cold_only.slots[0].state > 0.80);
        assert!(flood_scour.slots[0].state < 0.01);
    }

    #[test]
    fn air_frost_kills_floating_mat_but_water_shields_submerged_mat() {
        let mut car = SideCar::new(
            vec![
                ArchetypeSlot::new(
                    "submerged",
                    NicheEnvelope::default_for(ArchetypeKind::SubmergedMat),
                    0.80,
                ),
                ArchetypeSlot::new(
                    "floating",
                    NicheEnvelope::default_for(ArchetypeKind::FloatingMat),
                    0.80,
                ),
            ],
            None,
        );
        let frost_night = WaterEnvironment {
            water_temp_c: 11.5,
            air_temp_min_c: -3.0,
            ..Default::default()
        };
        car.tick_slow_clock(&frost_night, 1.0);
        assert!(
            car.slots[0].state > 0.78,
            "submerged mat shielded by water thermal mass"
        );
        assert!(
            car.slots[1].state < 0.01,
            "floating mat killed by single hard air frost"
        );
    }

    #[test]
    fn mobile_disturber_triggers_diurnal_weir_and_bioturbation_kick() {
        let car = SideCar::new(
            vec![ArchetypeSlot::new(
                "wading_herd",
                NicheEnvelope::default_for(ArchetypeKind::MobileDisturber),
                0.0,
            )],
            None,
        );
        let afternoon = WaterEnvironment {
            air_temp_max_c: 37.0,
            depth_m: 1.2,
            velocity_m_s: 0.45,
            hour_of_day: Some(14.5),
            ..Default::default()
        };
        let night = WaterEnvironment {
            hour_of_day: Some(22.0),
            ..afternoon
        };
        let m_day = car.evaluate(&afternoon);
        let m_night = car.evaluate(&night);
        assert!(m_day.delta_manning_n > 0.05 && m_day.delta_area_fraction > 0.30);
        assert!(m_day.sediment_kick_kg_m2_s > 0.001);
        assert_eq!(m_night.delta_manning_n, 0.0);
        assert_eq!(m_night.sediment_kick_kg_m2_s, 0.0);
    }

    #[test]
    fn bank_locker_spikes_critical_shear_and_responds_to_nutrient_return() {
        let env_sterile = WaterEnvironment {
            water_temp_c: 18.0,
            nutrient_multiplier: 1.0,
            ..Default::default()
        };
        let env_enriched = WaterEnvironment {
            nutrient_multiplier: 2.2,
            ..env_sterile
        };
        let mut sterile = SideCar::new(
            vec![ArchetypeSlot::new(
                "pioneer_roots",
                NicheEnvelope::default_for(ArchetypeKind::BankLocker),
                0.05,
            )],
            None,
        );
        let mut enriched = sterile.clone();
        for _ in 0..25 {
            sterile.tick_slow_clock(&env_sterile, 1.0);
            enriched.tick_slow_clock(&env_enriched, 1.0);
        }
        assert!(enriched.slots[0].state > sterile.slots[0].state + 0.15);
        assert!(enriched.evaluate(&env_enriched).delta_critical_shear_pa > 40.0);
    }

    #[test]
    fn management_respects_intervention_lag_permit_window_and_chemical_bod_pulse() {
        let base_slot = ArchetypeSlot::new(
            "sav",
            NicheEnvelope::default_for(ArchetypeKind::SubmergedMat),
            0.95,
        );
        let mech_policy = ManagementPolicy {
            choke_threshold_fraction: 0.25,
            intervention_lag_days: 14.0,
            permitted_days_of_year: Some((200, 260)),
            residual_fraction: 0.10,
            method: ClearingMethod::Mechanical,
        };
        let chem_policy = ManagementPolicy {
            method: ClearingMethod::Chemical,
            ..mech_policy
        };

        let mut mech = SideCar::new(vec![base_slot.clone()], Some(mech_policy));
        let mut chem = SideCar::new(vec![base_slot], Some(chem_policy));

        // 15 choked days during migration blackout (DOY 170..185): lag met, but permit blocked!
        let mut env = WaterEnvironment {
            water_temp_c: 22.0,
            depth_m: 1.6,
            day_of_year: 170,
            ..Default::default()
        };
        for d in 0..15 {
            env.day_of_year = 170 + d;
            let m = chem.tick_slow_clock(&env, 1.0);
            assert!(!m.cleared_this_tick, "must not clear outside permit window");
            mech.tick_slow_clock(&env, 1.0);
        }
        assert!(chem.slots[0].state > 0.90);

        // First permitted day (DOY 200): both clear immediately; chemical dumps BOD pulse, mechanical dumps 0 BOD!
        env.day_of_year = 200;
        let out_mech = mech.tick_slow_clock(&env, 1.0);
        let out_chem = chem.tick_slow_clock(&env, 1.0);
        assert!(out_mech.cleared_this_tick && out_chem.cleared_this_tick);
        assert_eq!(out_mech.bod_pulse_mg_l, 0.0);
        assert!(out_chem.bod_pulse_mg_l > 3.5);
        assert!(chem.slots[0].state <= 0.1001);
    }

    #[test]
    fn biocar_seasons_lunar_cycles_stst_and_floodplain_litter_hypoxia_work_cleanly() {
        // 1. Season & lunar spring-neap alignment
        let mut env = WaterEnvironment {
            water_temp_c: 28.0,
            velocity_m_s: 0.08,
            depth_m: 1.5,
            day_of_year: 45, // February
            southern_hemisphere: true,
            lunar_phase: Some(0.50),    // Full moon -> spring tide (+1.0)
            hour_of_day: Some(22.5),    // Nocturnal window
            is_flood_tide: Some(false), // Ebb tide
            ..Default::default()
        };
        assert_eq!(env.resolved_month(), 2);
        assert_eq!(env.season(), Season::Summer);
        assert!((env.resolved_spring_neap_index() - 1.0).abs() < 1e-12);

        // 2. Floodplain forest canopy drag + leaf-litter SOD + nocturnal spring-tide ebb STST
        let mut canopy_env = NicheEnvelope::default_for(ArchetypeKind::BankLocker);
        canopy_env.max_delta_manning_n = 0.095;
        canopy_env.litter_sod_g_o2_m2_day = 6.5;
        canopy_env.stst_swim_speed_m_s = -0.015; // Seaward ebb-riding outmigration
        canopy_env.stst_months = Some((1, 4));
        canopy_env.stst_spring_tide_min = 0.5;
        canopy_env.active_hours = (19.0, 5.0); // Nocturnal wrap-around window

        let sc = SideCar::new(vec![ArchetypeSlot::new("canopy", canopy_env, 1.0)], None);
        let m_ebb = sc.evaluate(&env);
        assert!(m_ebb.delta_manning_n > 0.09);
        assert!(m_ebb.benthic_do_demand_mg_l_day > 5.0);
        // Active ebb swimming upward (+0.015 m/s into upper current) during nocturnal spring ebb!
        assert!((m_ebb.vertical_migration_m_s - 0.015).abs() < 1e-12);

        // Flip to flood tide at same instant -> settles downward (-0.015 m/s toward bed)!
        env.is_flood_tide = Some(true);
        assert!((sc.evaluate(&env).vertical_migration_m_s + 0.015).abs() < 1e-12);

        // Quarter-moon neap tide (lunar_phase = 0.25 -> spring_neap_index = -1.0) gates off lunar STST
        env.lunar_phase = Some(0.25);
        assert!(sc.evaluate(&env).vertical_migration_m_s.abs() < 1e-15);

        // 3. Stagnant floodplain litter respiration drives DO into hypoxia (< 2 mg/L),
        //    whereas fast oxygenated mainstem channel stays > 6.5 mg/L!
        let do_floodplain = step_dissolved_oxygen_column(
            7.5,
            28.0,
            0.03,
            1.5,
            m_ebb.benthic_do_demand_mg_l_day,
            1.0,
            3.0 * 86_400.0,
        );
        let do_mainstem =
            step_dissolved_oxygen_column(7.5, 28.0, 1.40, 8.0, 0.3, 1.0, 3.0 * 86_400.0);
        assert!(do_floodplain < 1.5);
        assert!(do_mainstem > 6.5);
    }

    #[test]
    fn post_scour_hysteresis_resets_mats_cleans_gravel_and_tracks_bivalve_depuration() {
        let mut sc = SideCar::new(
            vec![ArchetypeSlot::new(
                "sav",
                NicheEnvelope::default_for(ArchetypeKind::SubmergedMat),
                0.85,
            )],
            None,
        );
        sc.tau_scour_pa = 10.0;
        sc.vulnerable_redd_months = Some((4, 6));

        let mut env = WaterEnvironment {
            peak_bed_shear_pa: 18.0,
            shields_mobilized: true,
            month: Some(2), // Pre-spawn winter flood cleans gravel without redd mortality
            climate_oni_c: 1.5,
            ..WaterEnvironment::default()
        };
        let m1 = sc.tick_slow_clock(&env, 1.0);
        assert!((m1.clean_spawning_gravel_state - 1.0).abs() < 1e-12);
        assert_eq!(m1.days_since_scour, 0.0);
        assert_eq!(m1.redd_scour_hazard, 0.0);
        assert!(sc.slots[0].state <= 0.05 + 1e-12);
        assert!(m1.climate_condition_multiplier < 1.0);

        // Receding limb: gravel slowly accumulates fines while floodplain 17-day pulse peaks.
        env.peak_bed_shear_pa = 2.0;
        env.shields_mobilized = false;
        env.continuous_inundation_days = 17.5;
        let m2 = sc.tick_slow_clock(&env, 5.0);
        assert!((m2.days_since_scour - 5.0).abs() < 1e-12);
        assert!(m2.clean_spawning_gravel_state > 0.85 && m2.clean_spawning_gravel_state < 1.0);
        assert!(m2.floodplain_zooplankton_pulse > 0.95);

        // Bivalve biokinetic uptake & depuration: Selenium (slow ke=0.015/d -> t_1/2 ~ 46 d) vs Bacteria (fast ke=0.7/d -> t_1/2 ~ 1 d).
        let clam_se = BenthicFilterParams {
            biomass_g_dry_m2: 15.0,
            clearance_m3_g_day_20c: 0.08,
            salinity_min_psu: 2.0,
            salinity_max_psu: 28.0,
            pseudofeces_ssc_mg_l: 150.0,
            hypoxia_do_mg_l: 2.0,
            ku_l_g_day_20c: 0.04,
            assimilation_efficiency: 0.65,
            ingestion_g_g_day_20c: 0.15,
            ke_per_day_20c: 0.015,
            theta: 1.05,
            somatic_growth_per_day: 0.0,
        };
        let exposed = step_benthic_filter(
            1.0, 2.0, 12.0, 20.0, 10.0, 35.0, 7.5, 2.5, 0.0, 5.0, &clam_se, 30.0,
        );
        assert!(exposed.tissue_ug_g_dry > 20.0);
        assert!((exposed.depuration_half_life_days - (std::f64::consts::LN_2 / 0.015)).abs() < 0.1);
        assert!(exposed.days_to_clear_criterion > 60.0);
    }
}
