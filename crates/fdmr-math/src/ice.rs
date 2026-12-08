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
}
