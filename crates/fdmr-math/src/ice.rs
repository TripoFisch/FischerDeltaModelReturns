//! Floating-roof open-channel ice hydraulics and 4-state seasonal cycle (`#273`).
//!
//! A frozen river or tidal channel behaves like a pipe for **friction** (the ice
//! ceiling adds a second boundary layer, nearly halving hydraulic radius `R_h`)
//! while remaining a **floating-roof open channel** for **pressure** (the ice
//! sheet hinges at the banks and rises or falls hydrostatically with discharge
//! and tide).
//!
//! Composite bed-and-ice Manning roughness follows Sabaneev (1948,
//! `ref:sabaneev1948`) and Beltaos (1995, `ref:beltaos1995`). Pure physics,
//! zero place names.

/// Hydrostatic submerged draft ratio `rho_ice / rho_water` for freshwater/estuarine ice.
pub const ICE_DRAFT_RATIO: f64 = 0.90;

/// Four-state seasonal river and estuary ice cycle (`#273`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum IceSeasonState {
    /// Ice-free water: standard open-channel hydraulics, wind stress, and reaeration.
    OpenSummer,
    /// Supercooled turbulent frazil and anchor-ice slush spike (`n_ice > n_bed`).
    FallFreezeUp,
    /// Continuous floating ice lid: zero wind/reaeration, Stefan thermal thickening,
    /// and thermally polished underside roughness.
    WinterLocked,
    /// Thermal or mechanical freshet breakup: ice-jam constrictions and release-wave
    /// (*jave*) bed-scour spikes (`ref:beltaos1995`).
    SpringBreakup,
}

impl IceSeasonState {
    /// Canonical lowercase contract identifier for the seasonal state.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::OpenSummer => "open_summer",
            Self::FallFreezeUp => "fall_freeze_up",
            Self::WinterLocked => "winter_locked",
            Self::SpringBreakup => "spring_breakup",
        }
    }
}

/// Sabaneev (1948, `ref:sabaneev1948`) closed-cover wide-channel composite Manning
/// roughness `n_c = ((n_bed^(3/2) + n_ice^(3/2)) / 2)^(2/3)`, s/m^(1/3).
#[must_use]
pub fn sabaneev_manning(n_bed: f64, n_ice: f64) -> f64 {
    let nb = n_bed.max(0.0);
    let ni = n_ice.max(0.0);
    f64::midpoint(nb.powf(1.5), ni.powf(1.5)).powf(2.0 / 3.0)
}

/// Perimeter-weighted Horton–Einstein–Sabaneev composite Manning roughness
/// (`ref:sabaneev1948`, `ref:beltaos1995`) for partial or full floating ice cover
/// `ice_cover` in `[0, 1]`:
///
/// `n_c = ((P_bed * n_bed^(3/2) + (ice_cover * W_top) * n_ice^(3/2)) / (P_bed + ice_cover * W_top))^(2/3)`.
///
/// Reduces identically to `n_bed` when `ice_cover == 0` and to [`sabaneev_manning`]
/// when `ice_cover == 1` and `P_bed == W_top`.
#[must_use]
pub fn composite_ice_manning(
    perim_bed_m: f64,
    width_top_m: f64,
    ice_cover: f64,
    n_bed: f64,
    n_ice: f64,
) -> f64 {
    let nb = n_bed.max(0.0);
    let ni = n_ice.max(0.0);
    let pb = perim_bed_m.max(0.0);
    let f = ice_cover.clamp(0.0, 1.0);
    let p_ice = f * width_top_m.max(0.0);
    let p_tot = pb + p_ice;
    if p_tot <= 0.0 || p_ice <= 0.0 {
        return nb;
    }
    ((pb * nb.powf(1.5) + p_ice * ni.powf(1.5)) / p_tot).powf(2.0 / 3.0)
}

/// Submerged hydrostatic ice draft `0.90 * ice_cover * ice_thickness_m` (m).
#[must_use]
pub fn submerged_draft_m(ice_cover: f64, ice_thickness_m: f64) -> f64 {
    ICE_DRAFT_RATIO * ice_cover.clamp(0.0, 1.0) * ice_thickness_m.max(0.0)
}

/// Effective liquid flow depth `h_eff = max(total_depth_m - 0.90 * cover * thickness, 0)` (m)
/// beneath a floating ice roof at total piezometric depth `total_depth_m`.
#[must_use]
pub fn effective_liquid_depth_m(total_depth_m: f64, ice_cover: f64, ice_thickness_m: f64) -> f64 {
    (total_depth_m.max(0.0) - submerged_draft_m(ice_cover, ice_thickness_m)).max(0.0)
}

/// Wide-channel normal liquid depth `h_eff` and total water-surface stage height
/// `H_total = h_eff + 0.90 * cover * thickness` (m) required to pass `discharge_m3s`
/// along bed slope `slope` under floating ice cover (`ref:beltaos1995`).
#[must_use]
pub fn wide_channel_normal_stage(
    discharge_m3s: f64,
    width_m: f64,
    slope: f64,
    n_bed: f64,
    ice_cover: f64,
    ice_thickness_m: f64,
    n_ice: f64,
) -> (f64, f64) {
    if discharge_m3s <= 0.0 || width_m <= 0.0 || slope <= 0.0 || n_bed <= 0.0 {
        let draft = submerged_draft_m(ice_cover, ice_thickness_m);
        return (0.0, draft);
    }
    let f = ice_cover.clamp(0.0, 1.0);
    let nc = composite_ice_manning(width_m, width_m, f, n_bed, n_ice);
    let q_unit = discharge_m3s / width_m;
    let h_eff = (q_unit * nc / slope.sqrt()).powf(0.6) * (1.0 + f).powf(0.4);
    let h_total = h_eff + submerged_draft_m(f, ice_thickness_m);
    (h_eff, h_total)
}

/// Tunable physical parameters for the 4-state seasonal river/estuary ice tracker.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct IceParams {
    /// Supercooling/freeze-up water temperature threshold (°C).
    pub freeze_water_temp_c: f64,
    /// Accumulated freezing degree-days (°C·day) required to lock a continuous winter cover.
    pub lock_afdd_c_days: f64,
    /// Stefan thermal ice growth coefficient (m / sqrt(°C·day); typical river range 0.018–0.027).
    pub stefan_alpha_m_per_sqrt_cdd: f64,
    /// Maximum thermal ice thickness cap (m).
    pub max_thickness_m: f64,
    /// Roughness `n_ice` of turbulent fall frazil/anchor-ice slush (s/m^(1/3)).
    pub n_frazil_slush: f64,
    /// Roughness `n_ice` of thermally polished mid-winter ice underside (s/m^(1/3)).
    pub n_winter_smooth: f64,
    /// Roughness `n_ice` of fractured spring breakup ice jams (s/m^(1/3)).
    pub n_breakup_jam: f64,
    /// Time constant (days) over which winter underside slush polishes toward `n_winter_smooth`.
    pub polish_tau_days: f64,
    /// Accumulated spring thawing degree-days (°C·day) triggering thermal breakup.
    pub thermal_breakup_atdd_c_days: f64,
    /// Discharge surge ratio `Q / Q_lock` triggering mechanical breakup (`ref:beltaos1995`).
    pub mechanical_breakup_q_ratio: f64,
    /// Melting rate per thawing degree-day during spring breakup (m / (°C·day)).
    pub breakup_melt_m_per_cdd: f64,
    /// Peak port constriction fraction `[0, 0.85]` during active breakup jamming.
    pub breakup_jam_constriction: f64,
    /// Bed-scour shear multiplier during spring breakup *javes* (`>= 1.0`).
    pub breakup_scour_multiplier: f64,
}

impl Default for IceParams {
    fn default() -> Self {
        Self {
            freeze_water_temp_c: 0.2,
            lock_afdd_c_days: 25.0,
            stefan_alpha_m_per_sqrt_cdd: 0.022,
            max_thickness_m: 1.50,
            n_frazil_slush: 0.055,
            n_winter_smooth: 0.014,
            n_breakup_jam: 0.068,
            polish_tau_days: 20.0,
            thermal_breakup_atdd_c_days: 35.0,
            mechanical_breakup_q_ratio: 2.2,
            breakup_melt_m_per_cdd: 0.018,
            breakup_jam_constriction: 0.35,
            breakup_scour_multiplier: 2.8,
        }
    }
}

/// Snapshot of channel hydraulic modifiers produced by [`SeasonalIceTracker`].
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct IceModifiers {
    pub state: IceSeasonState,
    pub ice_cover: f64,
    pub ice_thickness_m: f64,
    pub n_ice: f64,
    /// Multiplier `[0, 1]` on surface wind stress and wave mixing (`0` under full lock).
    pub surface_wind_factor: f64,
    /// Multiplier `[0, 1]` on atmospheric gas exchange / reaeration (`0` under full lock).
    pub reaeration_factor: f64,
    /// Fractional port area constriction `[0, <1)` during freeze-up or breakup jams.
    pub port_constriction: f64,
    /// Multiplier `>= 1` on vertical turbulent mixing and bed scour.
    pub bed_scour_multiplier: f64,
}

/// Causal 4-state seasonal ice-cover state machine (`#273`).
#[derive(Debug, Clone, PartialEq)]
pub struct SeasonalIceTracker {
    pub params: IceParams,
    pub state: IceSeasonState,
    pub ice_cover: f64,
    pub ice_thickness_m: f64,
    pub n_ice: f64,
    pub afdd_c_days: f64,
    pub atdd_c_days: f64,
    pub lock_discharge_m3s: f64,
}

impl SeasonalIceTracker {
    /// New tracker starting in ice-free [`IceSeasonState::OpenSummer`].
    #[must_use]
    pub fn new(params: IceParams) -> Self {
        Self {
            params,
            state: IceSeasonState::OpenSummer,
            ice_cover: 0.0,
            ice_thickness_m: 0.0,
            n_ice: params.n_winter_smooth,
            afdd_c_days: 0.0,
            atdd_c_days: 0.0,
            lock_discharge_m3s: 0.0,
        }
    }

    /// Current channel modifiers without advancing the clock.
    #[must_use]
    pub fn modifiers(&self) -> IceModifiers {
        let f = self.ice_cover.clamp(0.0, 1.0);
        let open_share = (1.0 - f).clamp(0.0, 1.0);
        let (constriction, scour) = match self.state {
            IceSeasonState::OpenSummer | IceSeasonState::WinterLocked => (0.0, 1.0),
            IceSeasonState::FallFreezeUp => (0.12 * f, 1.0 + 0.6 * f),
            IceSeasonState::SpringBreakup => (
                (self.params.breakup_jam_constriction * f).clamp(0.0, 0.85),
                1.0 + (self.params.breakup_scour_multiplier - 1.0) * f,
            ),
        };
        IceModifiers {
            state: self.state,
            ice_cover: f,
            ice_thickness_m: self.ice_thickness_m.max(0.0),
            n_ice: self.n_ice,
            surface_wind_factor: open_share,
            reaeration_factor: open_share,
            port_constriction: constriction,
            bed_scour_multiplier: scour,
        }
    }

    /// Advance the seasonal ice state over `dt_s` seconds.
    pub fn step(
        &mut self,
        dt_s: f64,
        air_temp_c: f64,
        water_temp_c: f64,
        discharge_m3s: f64,
    ) -> IceModifiers {
        if !dt_s.is_finite() || dt_s <= 0.0 {
            return self.modifiers();
        }
        let days = dt_s / 86_400.0;
        let freeze_dd = (-air_temp_c).max(0.0) * days;
        let thaw_dd = air_temp_c.max(0.0) * days;
        let q = discharge_m3s.max(0.0);

        match self.state {
            IceSeasonState::OpenSummer => {
                if water_temp_c <= self.params.freeze_water_temp_c && air_temp_c < 0.0 {
                    self.state = IceSeasonState::FallFreezeUp;
                    self.afdd_c_days = freeze_dd;
                    self.atdd_c_days = 0.0;
                    self.n_ice = self.params.n_frazil_slush;
                    let progress =
                        (self.afdd_c_days / self.params.lock_afdd_c_days.max(1e-3)).clamp(0.0, 1.0);
                    self.ice_cover = progress;
                    self.ice_thickness_m = (self.params.stefan_alpha_m_per_sqrt_cdd
                        * self.afdd_c_days.sqrt())
                    .min(self.params.max_thickness_m);
                }
            }
            IceSeasonState::FallFreezeUp => {
                if freeze_dd > 0.0 {
                    self.afdd_c_days += freeze_dd;
                    self.atdd_c_days = (self.atdd_c_days - 0.5 * freeze_dd).max(0.0);
                    let progress =
                        (self.afdd_c_days / self.params.lock_afdd_c_days.max(1e-3)).clamp(0.0, 1.0);
                    self.ice_cover = progress;
                    self.ice_thickness_m = (self.params.stefan_alpha_m_per_sqrt_cdd
                        * self.afdd_c_days.sqrt())
                    .min(self.params.max_thickness_m);
                    if self.afdd_c_days >= self.params.lock_afdd_c_days {
                        self.state = IceSeasonState::WinterLocked;
                        self.ice_cover = 1.0;
                        self.lock_discharge_m3s = q.max(1e-3);
                    }
                } else if thaw_dd > 0.0 {
                    self.afdd_c_days = (self.afdd_c_days - thaw_dd).max(0.0);
                    self.ice_cover =
                        (self.afdd_c_days / self.params.lock_afdd_c_days.max(1e-3)).clamp(0.0, 1.0);
                    self.ice_thickness_m = (self.ice_thickness_m
                        - self.params.breakup_melt_m_per_cdd * thaw_dd)
                        .max(0.0);
                    if self.afdd_c_days <= 0.0 || self.ice_thickness_m <= 1e-3 {
                        self.reset_to_summer();
                    }
                }
            }
            IceSeasonState::WinterLocked => {
                if freeze_dd > 0.0 {
                    self.afdd_c_days += freeze_dd;
                    let target_h = (self.params.stefan_alpha_m_per_sqrt_cdd
                        * self.afdd_c_days.sqrt())
                    .min(self.params.max_thickness_m);
                    self.ice_thickness_m = self.ice_thickness_m.max(target_h);
                    let decay = (-days / self.params.polish_tau_days.max(0.1)).exp();
                    self.n_ice = self.params.n_winter_smooth
                        + (self.n_ice - self.params.n_winter_smooth) * decay;
                }
                if thaw_dd > 0.0 {
                    self.atdd_c_days += thaw_dd;
                }
                let mech_trigger = self.lock_discharge_m3s > 0.0
                    && q >= self.params.mechanical_breakup_q_ratio * self.lock_discharge_m3s;
                let therm_trigger = self.atdd_c_days >= self.params.thermal_breakup_atdd_c_days;
                if mech_trigger || therm_trigger {
                    self.state = IceSeasonState::SpringBreakup;
                    self.n_ice = self.params.n_breakup_jam;
                }
            }
            IceSeasonState::SpringBreakup => {
                let effective_thaw = thaw_dd + 0.5 * water_temp_c.max(0.0) * days;
                let mech_flush = if self.lock_discharge_m3s > 0.0 && q > self.lock_discharge_m3s {
                    0.015 * (q / self.lock_discharge_m3s - 1.0) * days
                } else {
                    0.0
                };
                self.ice_thickness_m = (self.ice_thickness_m
                    - self.params.breakup_melt_m_per_cdd * effective_thaw
                    - mech_flush)
                    .max(0.0);
                self.ice_cover = (self.ice_cover - 0.12 * days - 0.5 * mech_flush).clamp(0.0, 1.0);
                if self.ice_thickness_m <= 0.01 || self.ice_cover <= 0.01 {
                    self.reset_to_summer();
                }
            }
        }
        self.modifiers()
    }

    fn reset_to_summer(&mut self) {
        self.state = IceSeasonState::OpenSummer;
        self.ice_cover = 0.0;
        self.ice_thickness_m = 0.0;
        self.n_ice = self.params.n_winter_smooth;
        self.afdd_c_days = 0.0;
        self.atdd_c_days = 0.0;
        self.lock_discharge_m3s = 0.0;
    }
}

/// Minimum liquid film thickness, m, bounding cryogenic solute exclusion so
/// completely grounded ice shelves remain numerically finite (`#275`).
pub const MIN_EXCLUSION_LIQUID_DEPTH_M: f64 = 0.05;

/// Default top-ceiling quadratic drag coefficient beneath coastal sea ice (`#274`, `ref:macdonald1991`).
pub const DEFAULT_CD_ICE_CEILING: f64 = 0.0050;

/// Cryogenic solute-exclusion concentration multiplier `h_total / max(h_liquid, MIN_EXCLUSION_LIQUID_DEPTH_M)`
/// (`>= 1.0`) for dissolved chemicals rejected from the ice crystal lattice (`#275`, `ref:beltaos1995`).
#[must_use]
pub fn solute_exclusion_factor(total_depth_m: f64, ice_cover: f64, ice_thickness_m: f64) -> f64 {
    let h_tot = total_depth_m.max(0.0);
    if h_tot <= MIN_EXCLUSION_LIQUID_DEPTH_M {
        return 1.0;
    }
    let h_liq = effective_liquid_depth_m(h_tot, ice_cover, ice_thickness_m)
        .max(MIN_EXCLUSION_LIQUID_DEPTH_M)
        .min(h_tot);
    (h_tot / h_liq).max(1.0)
}

/// Concentrates an open-water dissolved concentration `open_conc` (`kg/m³` or `mg/L`)
/// into the liquid layer beneath floating ice while conserving column-integrated dissolved
/// mass `C_liquid * h_liquid == open_conc * h_total` (`#275`).
/// Returns `(liquid_concentration, column_mass_per_m2)`.
#[must_use]
pub fn exclude_dissolved_concentration(
    open_conc: f64,
    total_depth_m: f64,
    ice_cover: f64,
    ice_thickness_m: f64,
) -> (f64, f64) {
    let c0 = open_conc.max(0.0);
    let h_tot = total_depth_m.max(0.0);
    if h_tot <= 0.0 {
        return (c0, 0.0);
    }
    let factor = solute_exclusion_factor(h_tot, ice_cover, ice_thickness_m);
    let c_liq = c0 * factor;
    let h_liq = (h_tot / factor).max(0.0);
    (c_liq, c_liq * h_liq)
}

/// Phase state of a pollutant parcel in a freezing river (`#275`, `ref:fingashollebone2003`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum IceParcelPhase {
    /// Moving with the liquid water column and weathering normally.
    FreeWater,
    /// Scavenged by frazil slush and frozen into the ice lid ("Tupperware effect"):
    /// weathering clocks frozen to zero; immobile in landfast ice or drifting with floes.
    Encapsulated,
}

/// Parameters governing frazil oil/particulate encapsulation and spring breakup melt-out (`#275`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct FrazilEncapsulationParams {
    /// First-order scavenging rate during `FallFreezeUp` at full frazil cover (`1/s`; default ~4 h e-folding).
    pub frazil_scavenge_rate_per_s: f64,
    /// Ice-cover fraction above which `WinterLocked` ice is landfast (`drift = 0.0`).
    pub landfast_cover_threshold: f64,
    /// Mean spring breakup thermal melt-out release rate (`1/day`; default `0.07/day` -> ~2-3 week smear).
    pub breakup_release_per_day: f64,
}

impl Default for FrazilEncapsulationParams {
    fn default() -> Self {
        Self {
            frazil_scavenge_rate_per_s: 1.0 / (4.0 * 3_600.0),
            landfast_cover_threshold: 0.95,
            breakup_release_per_day: 0.07,
        }
    }
}

/// Deterministic Eulerian/inventory advance of `(free_mass_kg, encapsulated_mass_kg)`
/// across one step `dt_s` under `season_state` (`#275`, `ref:fingashollebone2003`).
///
/// Dissolved substances (`!floats && particulate_fraction <= 0.0`) remain 100% in `FreeWater`.
/// Floating oils and sediment-bound particulates scavenge into `Encapsulated` during
/// `FallFreezeUp`, remain locked with zero weathering during `WinterLocked`, and release
/// smoothly over a 2-4 week thermal curve during `SpringBreakup` (or completely upon `OpenSummer`).
/// Total mass `free_mass + encapsulated_mass` is conserved identically.
#[must_use]
#[allow(clippy::too_many_arguments)]
pub fn step_encapsulated_inventory(
    free_mass_kg: f64,
    encapsulated_mass_kg: f64,
    floats: bool,
    particulate_fraction: f64,
    season_state: IceSeasonState,
    ice_cover: f64,
    water_temp_c: f64,
    dt_s: f64,
    params: &FrazilEncapsulationParams,
) -> (f64, f64) {
    let free = free_mass_kg.max(0.0);
    let encap = encapsulated_mass_kg.max(0.0);
    if !dt_s.is_finite() || dt_s <= 0.0 {
        return (free, encap);
    }
    let scavengeable_share = if floats {
        1.0
    } else {
        particulate_fraction.clamp(0.0, 1.0)
    };
    match season_state {
        IceSeasonState::OpenSummer => (free + encap, 0.0),
        IceSeasonState::FallFreezeUp => {
            if scavengeable_share <= 0.0 {
                return (free, encap);
            }
            let k = params.frazil_scavenge_rate_per_s.max(0.0) * ice_cover.clamp(0.0, 1.0);
            let moved = free * scavengeable_share * (1.0 - (-k * dt_s).exp());
            ((free - moved).max(0.0), encap + moved)
        }
        IceSeasonState::WinterLocked => (free, encap),
        IceSeasonState::SpringBreakup => {
            if ice_cover <= 0.01 {
                return (free + encap, 0.0);
            }
            let thaw_boost = 1.0 + 0.25 * water_temp_c.max(0.0);
            let k_rel = (params.breakup_release_per_day.max(0.0) / 86_400.0) * thaw_boost;
            let released = encap * (1.0 - (-k_rel * dt_s).exp());
            (free + released, (encap - released).max(0.0))
        }
    }
}

/// Advection speed (m/s) and effective weathering time step (s) for a parcel in `phase` (`#275`).
/// When `IceParcelPhase::Encapsulated`:
/// - effective weathering `dt` is identically `0.0` ("Tupperware effect", `ref:fingashollebone2003`);
/// - advection velocity is `0.0` in landfast `WinterLocked` ice (`ice_cover >= landfast_threshold`)
///   and `floe_drift_m_s` during mobile freeze-up or spring-breakup floe rafting.
#[must_use]
pub fn parcel_kinematics_under_ice(
    phase: IceParcelPhase,
    season_state: IceSeasonState,
    ice_cover: f64,
    water_velocity_m_s: f64,
    floe_drift_m_s: f64,
    dt_s: f64,
    landfast_threshold: f64,
) -> (f64, f64) {
    match phase {
        IceParcelPhase::FreeWater => (water_velocity_m_s, dt_s.max(0.0)),
        IceParcelPhase::Encapsulated => {
            let locked = season_state == IceSeasonState::WinterLocked
                && ice_cover >= landfast_threshold.clamp(0.0, 1.0);
            let v = if locked { 0.0 } else { floe_drift_m_s };
            (v, 0.0)
        }
    }
}

/// Surface vertical eddy diffusivity `K_z` (m²/s) for a coastal river plume under sea ice (`#274`):
/// - `ice_cover >= 0.99`: wind/wave mixing shuts down to `kz_background_m2_s` (`K_z -> 0`,
///   preserving a sharp 2-5 m under-ice freshwater pancake, `ref:macdonald1991`);
/// - `0.10 < ice_cover < 0.80`: fractured mobile pack ice acts as wind-driven keel form-drag
///   "giant paddles", boosting vertical entrainment above the open-water wind baseline;
/// - `ice_cover == 0.0`: reduces identically to `kz_background_m2_s + kz_wind_coeff * wind^2`.
#[must_use]
pub fn under_ice_vertical_diffusivity(
    ice_cover: f64,
    wind_speed_m_s: f64,
    kz_background_m2_s: f64,
    kz_wind_coeff: f64,
    paddle_peak_boost: f64,
) -> f64 {
    let f = ice_cover.clamp(0.0, 1.0);
    let kz_bg = kz_background_m2_s.max(0.0);
    let w2 = wind_speed_m_s.max(0.0).powi(2);
    let kz_open_wind = kz_wind_coeff.max(0.0) * w2;
    if f >= 0.99 {
        return kz_bg;
    }
    let wind_multiplier = if f <= 0.10 {
        // Smooth ramp from open water (1.0) up into the fractured-floe regime at f = 0.10.
        1.0 + (paddle_peak_boost.max(0.0) * 0.25) * (f / 0.10)
    } else if f < 0.80 {
        // Parabolic pack-ice keel form-drag boost peaking near f = 0.45 ("giant paddles").
        let s = (f - 0.10) / 0.70;
        let arch = 4.0 * s * (1.0 - s);
        (1.0 - f) + paddle_peak_boost.max(0.0) * arch
    } else {
        // Rapid shutdown between 0.80 and 0.99 as leads close into a continuous ice lid.
        (1.0 - f) / 0.19 * (1.0 - 0.80)
    };
    kz_bg + kz_open_wind * wind_multiplier.max(0.0)
}

/// Upside-down Ekman depth-integrated volume transport `(m_ek_x, m_ek_y)` (m²/s) beneath a
/// stationary sea-ice ceiling (`#274`, `ref:macdonald1991`).
///
/// Ceiling stress on the plume is `tau_ice / rho = -C_d_ice * |u| * (u, v)`, giving
/// Coriolis-balanced transport `(tau_ice_y / f, -tau_ice_x / f)`, which deflects to the right
/// of forward plume motion in the Northern Hemisphere (`f > 0`), steering an along-coast
/// buoyant current slightly further offshore.
#[must_use]
pub fn upside_down_ekman_transport(
    u_plume_m_s: f64,
    v_plume_m_s: f64,
    cd_ice: f64,
    coriolis_f_per_s: f64,
) -> (f64, f64) {
    if coriolis_f_per_s.abs() < 1e-6 {
        return (0.0, 0.0);
    }
    let speed = u_plume_m_s.hypot(v_plume_m_s);
    let tau_x_over_rho = -cd_ice.max(0.0) * speed * u_plume_m_s;
    let tau_y_over_rho = -cd_ice.max(0.0) * speed * v_plume_m_s;
    (
        tau_y_over_rho / coriolis_f_per_s,
        -tau_x_over_rho / coriolis_f_per_s,
    )
}

/// Inverted surface-only leaky-barrier port law for offshore grounded pack-ice pressure
/// ridges (*stamukhi*, keels `h_keel_m` deep; `#274`, `ref:macdonald1991`).
///
/// Blocks the upper `0..h_keel_m` surface layer completely (`q_under_m3_s == 0`) while the
/// inshore buoyant freshwater pancake `h_plume_inshore_m <= h_keel_m`, pooling an under-ice
/// freshwater lake; once `h_plume_inshore_m > h_keel_m`, buoyant water spills underneath the
/// keel by reduced-gravity internal orifice/weir discharge.
/// Returns `(underflow_discharge_m3_s, blocked_upper_depth_m)`.
#[must_use]
pub fn stamukhi_surface_barrier_exchange(
    h_plume_inshore_m: f64,
    h_keel_m: f64,
    width_m: f64,
    rho_plume_kg_m3: f64,
    rho_ambient_kg_m3: f64,
    cd_orifice: f64,
) -> (f64, f64) {
    let h_p = h_plume_inshore_m.max(0.0);
    let h_k = h_keel_m.max(0.0);
    let blocked = h_p.min(h_k);
    if h_p <= h_k || width_m <= 0.0 || rho_ambient_kg_m3 <= rho_plume_kg_m3 {
        return (0.0, blocked);
    }
    let excess = h_p - h_k;
    let g_prime = crate::G * ((rho_ambient_kg_m3 - rho_plume_kg_m3) / rho_ambient_kg_m3).max(0.0);
    let q_under = cd_orifice.clamp(0.0, 1.5) * width_m * excess * (2.0 * g_prime * excess).sqrt();
    (q_under, blocked)
}

/// State of a reduced-order 2-layer coastal river plume box under sea ice (`#274`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct UnderIcePlumeColumn {
    /// Horizontal planform area of the coastal plume cell (m²).
    pub area_m2: f64,
    /// Upper buoyant plume thickness (m).
    pub h_upper_m: f64,
    /// Lower ambient marine layer thickness (m).
    pub h_lower_m: f64,
    /// Upper-layer forward jet speed (m/s).
    pub u_upper_m_s: f64,
    /// Upper-layer practical salinity (psu).
    pub s_upper_psu: f64,
    /// Lower-layer practical salinity (psu).
    pub s_lower_psu: f64,
}

/// Advance [`UnderIcePlumeColumn`] over `dt_s` with top-ceiling ice drag `cd_ice`,
/// interfacial drag `cd_interface`, ice-modulated vertical mixing `K_z`, river inflow,
/// and *stamukhi* keel barrier outflow (`#274`, `ref:macdonald1991`).
///
/// Returns `(updated_column, stamukhi_underflow_m3_s, effective_kz_m2_s)`.
/// Strictly conserves total water volume `(V_upper + V_lower)` and salt mass
/// `(V_upper * S_upper + V_lower * S_lower)` across vertical mixing, inflow, and outflow.
#[must_use]
#[allow(clippy::too_many_arguments)]
pub fn step_under_ice_plume_column(
    col: UnderIcePlumeColumn,
    dt_s: f64,
    ice_cover: f64,
    wind_speed_m_s: f64,
    q_river_in_m3_s: f64,
    s_river_psu: f64,
    h_keel_m: f64,
    barrier_width_m: f64,
    cd_ice: f64,
    cd_interface: f64,
    kz_background_m2_s: f64,
    kz_wind_coeff: f64,
    paddle_peak_boost: f64,
) -> (UnderIcePlumeColumn, f64, f64) {
    if !dt_s.is_finite() || dt_s <= 0.0 || col.area_m2 <= 0.0 {
        return (col, 0.0, 0.0);
    }
    let f = ice_cover.clamp(0.0, 1.0);
    let kz = under_ice_vertical_diffusivity(
        f,
        wind_speed_m_s,
        kz_background_m2_s,
        kz_wind_coeff,
        paddle_peak_boost,
    );

    // 1. River inflow adds fresh/low-salinity volume to the upper pancake
    let dv_in = q_river_in_m3_s.max(0.0) * dt_s;
    let mut v_up = (col.h_upper_m.max(0.05) * col.area_m2) + dv_in;
    let mut m_salt_up = (col.h_upper_m.max(0.05) * col.area_m2) * col.s_upper_psu.max(0.0)
        + dv_in * s_river_psu.max(0.0);
    let v_lo = col.h_lower_m.max(0.5) * col.area_m2;
    let mut m_salt_lo = v_lo * col.s_lower_psu.max(0.0);

    // 2. Inverted stamukhi pressure-ridge barrier outflow from upper layer once h_upper > h_keel
    let h_up_pre = v_up / col.area_m2;
    let s_up_pre = m_salt_up / v_up;
    let s_lo_pre = m_salt_lo / v_lo;
    let rho_up = 1000.0 + 0.78 * s_up_pre;
    let rho_lo = 1000.0 + 0.78 * s_lo_pre;
    let (q_out_raw, _) = stamukhi_surface_barrier_exchange(
        h_up_pre,
        h_keel_m,
        barrier_width_m,
        rho_up,
        rho_lo,
        0.62,
    );
    let max_export_v = ((h_up_pre - h_keel_m.max(0.05)).max(0.0) * col.area_m2).min(0.8 * v_up);
    let dv_out = (q_out_raw * dt_s).min(max_export_v);
    let q_out_eff = dv_out / dt_s;
    v_up -= dv_out;
    m_salt_up -= dv_out * s_up_pre;

    // 3. Conservative two-box vertical diffusive salt exchange (water-neutral, exact salt conservation)
    let h_up = (v_up / col.area_m2).max(0.05);
    let h_lo = (v_lo / col.area_m2).max(0.5);
    let dz = f64::midpoint(h_up, h_lo).max(0.25);
    let exch_vol = (kz * col.area_m2 / dz * dt_s).min(0.45 * v_up.min(v_lo));
    let s_up_mid = m_salt_up / v_up;
    let s_lo_mid = m_salt_lo / v_lo;
    let dsalt_up = exch_vol * (s_lo_mid - s_up_mid);
    m_salt_up += dsalt_up;
    m_salt_lo -= dsalt_up;

    // 4. Upper-jet momentum decay under top-ceiling quadratic ice drag + bottom interfacial shear
    let drag_total = f * cd_ice.max(0.0) + cd_interface.max(0.0);
    // Exact analytic decay of du/dt = -(drag_total / h_up) * |u| * u:
    let u0 = col.u_upper_m_s;
    let u_new = if u0.abs() > 0.0 && drag_total > 0.0 {
        u0 / (1.0 + (drag_total / h_up) * u0.abs() * dt_s)
    } else {
        u0
    };

    (
        UnderIcePlumeColumn {
            area_m2: col.area_m2,
            h_upper_m: v_up / col.area_m2,
            h_lower_m: v_lo / col.area_m2,
            u_upper_m_s: u_new,
            s_upper_psu: (m_salt_up / v_up).max(0.0),
            s_lower_psu: (m_salt_lo / v_lo).max(0.0),
        },
        q_out_eff,
        kz,
    )
}

/// Smooth hydraulic Froude-number ice-bridging factor (`#273`, Ashton 1986 / Beltaos 2013):
/// returns `1.0` when open-water Froude number `Fr = |u| / sqrt(g * h) <= fr_crit` (allowing static
/// thermal sheet-ice cover to bridge across the channel), and decays smoothly to `0.0` on high-Froude
/// steep riffles where hydrodynamic drag sweeps frazil pans downstream without bridging.
#[must_use]
pub fn froude_ice_bridging_factor(velocity_m_s: f64, depth_m: f64, fr_crit: f64) -> f64 {
    let h = depth_m.max(0.05);
    let fc = fr_crit.max(0.01);
    let fr = velocity_m_s.abs() / (9.80665 * h).sqrt();
    if fr <= fc {
        1.0
    } else {
        let excess = (fr - fc) / (0.35 * fc);
        1.0 / (1.0 + excess.powi(4))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::saint_venant::Section;

    #[test]
    fn sabaneev_and_partial_cover_reduce_identically_at_open_and_locked_limits() {
        let nb = 0.025;
        let ni = 0.055;
        // Open water (cover = 0) -> exact n_bed
        assert!((composite_ice_manning(100.0, 100.0, 0.0, nb, ni) - nb).abs() < 1e-15);
        // Full cover wide channel (P_bed == W_top, cover = 1) -> exact Sabaneev formula
        let sab = sabaneev_manning(nb, ni);
        assert!((composite_ice_manning(100.0, 100.0, 1.0, nb, ni) - sab).abs() < 1e-15);
        // Equal roughness (ni == nb) -> n_c == nb, while normal depth at fixed Q rises by 2^(2/5)
        assert!((sabaneev_manning(nb, nb) - nb).abs() < 1e-15);
        let (h_open, s_open) = wide_channel_normal_stage(400.0, 120.0, 1e-4, nb, 0.0, 0.0, nb);
        let (h_liq, s_ice) = wide_channel_normal_stage(400.0, 120.0, 1e-4, nb, 1.0, 0.60, nb);
        assert!((h_open - s_open).abs() < 1e-15);
        let expected_ratio = 2.0_f64.powf(0.4); // 1.3195079...
        assert!((h_liq / h_open - expected_ratio).abs() < 1e-12);
        assert!((s_ice - (h_liq + 0.90 * 0.60)).abs() < 1e-12);
    }

    #[test]
    fn floating_roof_section_conserves_liquid_volume_and_doubles_wide_wetted_perimeter() {
        let sec = Section::rectangular(0.0, 100.0, 10.0);
        // 4.0 m of liquid water -> open-water stage is 4.0 m, area = 400 m2, perim = 108 m
        let open = sec.props_under_ice(4.0, 0.0, 0.0);
        assert!((open.area - 400.0).abs() < 1e-12);
        assert!((open.perim - 108.0).abs() < 1e-12);

        // Add a 0.50 m floating ice lid (draft = 0.45 m): piezometric stage rises to 4.45 m
        // while liquid flow area stays identically 400 m2 and wetted perimeter adds 100 m ceiling!
        let locked = sec.props_under_ice(4.45, 1.0, 0.50);
        assert!((locked.area - 400.0).abs() < 1e-12);
        assert!((locked.perim - 208.0).abs() < 1e-12);
    }

    #[test]
    fn seasonal_tracker_transitions_cleanly_across_all_four_states() {
        let mut tr = SeasonalIceTracker::new(IceParams::default());
        assert_eq!(tr.state, IceSeasonState::OpenSummer);

        // 1. Fall freeze-up onset: supercooled water + sub-zero air spikes frazil roughness
        let m_fall = tr.step(2.0 * 86_400.0, -5.0, 0.05, 150.0);
        assert_eq!(m_fall.state, IceSeasonState::FallFreezeUp);
        assert!(m_fall.n_ice > 0.05);
        assert!(m_fall.ice_cover > 0.0 && m_fall.ice_cover < 1.0);

        // 2. Sustained cold locks continuous winter lid: wind & reaeration drop to zero, underside polishes
        let mut m_win = m_fall;
        for _ in 0..25 {
            m_win = tr.step(86_400.0, -10.0, 0.0, 140.0);
        }
        assert_eq!(m_win.state, IceSeasonState::WinterLocked);
        assert!((m_win.ice_cover - 1.0).abs() < 1e-12);
        assert!(m_win.surface_wind_factor.abs() < 1e-15);
        assert!(m_win.reaeration_factor.abs() < 1e-15);
        assert!(m_win.n_ice < 0.030);
        assert!(m_win.ice_thickness_m > 0.30);

        // 3. Spring freshet surge (> 2.2x winter lock Q) triggers mechanical breakup jam & scour spike
        let m_brk = tr.step(86_400.0, 4.0, 1.5, 360.0);
        assert_eq!(m_brk.state, IceSeasonState::SpringBreakup);
        assert!(m_brk.port_constriction > 0.20);
        assert!(m_brk.bed_scour_multiplier > 2.0);
        assert!(m_brk.n_ice > 0.06);

        // 4. Continued spring warmth clears channel back to ice-free OpenSummer
        let mut m_sum = m_brk;
        for _ in 0..15 {
            m_sum = tr.step(86_400.0, 12.0, 8.0, 320.0);
        }
        assert_eq!(m_sum.state, IceSeasonState::OpenSummer);
        assert!(m_sum.ice_cover.abs() < 1e-15);
        assert!(m_sum.ice_thickness_m.abs() < 1e-15);
        assert!((m_sum.surface_wind_factor - 1.0).abs() < 1e-15);
    }

    #[test]
    fn solute_exclusion_amplifies_under_ice_concentration_and_conserves_dissolved_mass() {
        let h_tot = 2.0;
        let c_open = 10.0; // mg/L
        let (c_liq, col_mass) = exclude_dissolved_concentration(c_open, h_tot, 1.0, 1.0);
        // 1.0 m ice -> 0.90 m draft -> 1.10 m liquid depth -> factor = 2.0 / 1.1 = 1.81818...
        assert!(c_liq > 18.0);
        assert!((col_mass - c_open * h_tot).abs() < 1e-12);
    }

    #[test]
    fn frazil_encapsulation_conserves_mass_and_freezes_weathering_clock() {
        let p = FrazilEncapsulationParams::default();
        // Oil scavenges during FallFreezeUp
        let (f1, e1) = step_encapsulated_inventory(
            100.0,
            0.0,
            true,
            0.0,
            IceSeasonState::FallFreezeUp,
            0.75,
            0.0,
            6.0 * 3_600.0,
            &p,
        );
        assert!(e1 > 60.0);
        assert!(((f1 + e1) - 100.0).abs() < 1e-12);

        // Dissolved tracer (floats=false, particulate=0) never encapsulates
        let (fd, ed) = step_encapsulated_inventory(
            100.0,
            0.0,
            false,
            0.0,
            IceSeasonState::FallFreezeUp,
            0.90,
            0.0,
            12.0 * 3_600.0,
            &p,
        );
        assert!((fd - 100.0).abs() < 1e-12 && ed.abs() < 1e-15);

        // WinterLocked holds mass immobile with zero weathering dt
        let (v_lock, dt_w) = parcel_kinematics_under_ice(
            IceParcelPhase::Encapsulated,
            IceSeasonState::WinterLocked,
            1.0,
            0.8,
            0.5,
            3_600.0,
            0.95,
        );
        assert!(v_lock.abs() < 1e-15 && dt_w.abs() < 1e-15);

        // SpringBreakup drifts with floes and melts out over multi-week thermal curve
        let (v_brk, dt_brk) = parcel_kinematics_under_ice(
            IceParcelPhase::Encapsulated,
            IceSeasonState::SpringBreakup,
            0.60,
            1.1,
            0.95,
            3_600.0,
            0.95,
        );
        assert!((v_brk - 0.95).abs() < 1e-15 && dt_brk.abs() < 1e-15);
        let (f2, e2) = step_encapsulated_inventory(
            f1,
            e1,
            true,
            0.0,
            IceSeasonState::SpringBreakup,
            0.50,
            4.0,
            14.0 * 86_400.0,
            &p,
        );
        assert!(f2 > f1 + 0.5 * e1 && e2 > 0.0);
        assert!(((f2 + e2) - 100.0).abs() < 1e-12);
    }

    #[test]
    fn under_ice_plume_pancake_stamukhi_barrier_and_breakup_paddles_conserve_water_and_salt() {
        // 1. Locked winter ice kills wind diffusivity; fractured pack ice (f=0.45) boosts above open water!
        let kz_open = under_ice_vertical_diffusivity(0.0, 10.0, 1e-6, 2e-5, 2.4);
        let kz_locked = under_ice_vertical_diffusivity(1.0, 10.0, 1e-6, 2e-5, 2.4);
        let kz_paddles = under_ice_vertical_diffusivity(0.45, 10.0, 1e-6, 2e-5, 2.4);
        assert!((kz_locked - 1e-6).abs() < 1e-15);
        assert!(kz_paddles > kz_open * 1.5);

        // 2. Upside-down Ekman transport steers right of forward plume velocity in N. Hemisphere
        let (mx, my) = upside_down_ekman_transport(0.0, 0.80, DEFAULT_CD_ICE_CEILING, 1.35e-4);
        // Plume flowing +y (northward along eastern coast) -> ceiling stress -y -> Ekman transport -x (offshore!)
        assert!(mx < 0.0 && my.abs() < 1e-15);

        // 3. Stamukhi keel blocks 3.5 m plume behind 15 m ridge, spills once pooled to 16.5 m
        let (q_blocked, _) =
            stamukhi_surface_barrier_exchange(3.5, 15.0, 2_000.0, 1001.0, 1025.0, 0.62);
        let (q_spilling, _) =
            stamukhi_surface_barrier_exchange(16.5, 15.0, 2_000.0, 1001.0, 1025.0, 0.62);
        assert!(q_blocked.abs() < 1e-15);
        assert!(q_spilling > 100.0);

        // 4. Two-layer column step conserves total water & salt while decaying jet speed faster under ice
        let init = UnderIcePlumeColumn {
            area_m2: 1.0e7,
            h_upper_m: 3.0,
            h_lower_m: 22.0,
            u_upper_m_s: 1.0,
            s_upper_psu: 2.0,
            s_lower_psu: 32.0,
        };
        let v0 = (init.h_upper_m + init.h_lower_m) * init.area_m2;
        let s0 =
            (init.h_upper_m * init.s_upper_psu + init.h_lower_m * init.s_lower_psu) * init.area_m2;
        let (locked_col, q_out, _) = step_under_ice_plume_column(
            init,
            3_600.0,
            1.0,
            12.0,
            500.0,
            0.0,
            15.0,
            1_000.0,
            DEFAULT_CD_ICE_CEILING,
            0.001,
            1e-6,
            2e-5,
            2.4,
        );
        let (open_col, _, _) = step_under_ice_plume_column(
            init,
            3_600.0,
            0.0,
            12.0,
            500.0,
            0.0,
            15.0,
            1_000.0,
            DEFAULT_CD_ICE_CEILING,
            0.001,
            1e-6,
            2e-5,
            2.4,
        );
        assert!(q_out.abs() < 1e-15); // pooled behind 15 m stamukhi keel
        let v1 = (locked_col.h_upper_m + locked_col.h_lower_m) * locked_col.area_m2;
        let s1 = (locked_col.h_upper_m * locked_col.s_upper_psu
            + locked_col.h_lower_m * locked_col.s_lower_psu)
            * locked_col.area_m2;
        assert!((v1 - (v0 + 500.0 * 3_600.0)).abs() / v1 < 1e-13);
        assert!((s1 - s0).abs() / s0 < 1e-13);
        // Under-ice ceiling drag kills jet momentum faster AND keeps upper pancake fresher than wind-mixed open water!
        assert!(locked_col.u_upper_m_s < open_col.u_upper_m_s);
        assert!(locked_col.s_upper_psu < open_col.s_upper_psu);
    }
}
