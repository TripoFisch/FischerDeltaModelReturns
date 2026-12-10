//! Tidal marsh and flats as storage beside a mesh (#134): ground the tide
//! floods and drains that the mesh does not carry (a marsh plain beside its
//! sloughs, mudflats beside a channel), each unit filled and drained through
//! its mouth on the mesh with the tide.
//!
//! A unit is a level pool: its water stands at the level of the mesh's water
//! at its mouth, over its own ground (`Storage`, its volume against level
//! from the ground's cells). So it takes in, over a rising tide, the water
//! the level's rise covers it with, and gives it back as the tide falls: its
//! tidal prism, `V(high) - V(low)`; its flow is the rate its water changes,
//! as Boon (1975, ref:boon1975) took a marsh basin's discharge from its
//! hypsometry and the level in its creek. Its creeks' lag behind the mouth
//! is not taken: an assumption, which makes the prism the most the unit can
//! exchange in a tide.
//!
//! What its water carries is well mixed in it (`mixed`): water coming in
//! carries the mouth's, water going out the unit's own. A parcel near the
//! mouth goes in at the rate the water there does, and a stored one comes
//! back out at the rate the unit's water leaves (`switch`): the random-walk
//! form of the same exchange, as a dead zone's (`parcel::dead_zone_switch`).

use crate::rng::Rng;

/// A unit's water against level: `volumes[k]` m³ held when its water stands
/// at `levels[k]` m, rising; nothing below the first, and above the last its
/// area there (the last two rows' slope) times the rise.
#[derive(Debug, Clone, PartialEq)]
pub struct Storage {
    pub levels: Vec<f64>,
    pub volumes: Vec<f64>,
}

impl Storage {
    /// From its ground: each cell's ground level (m; NaN for none) on cells
    /// of `cell_area` m², the table every `step` m from the lowest ground to
    /// `top`.
    ///
    /// # Panics
    /// If `step` is not above 0.
    #[must_use]
    pub fn from_ground(ground: &[f64], cell_area: f64, top: f64, step: f64) -> Self {
        assert!(step > 0.0, "a table step above 0");
        let mut z: Vec<f64> = ground.iter().copied().filter(|v| v.is_finite()).collect();
        z.sort_by(f64::total_cmp);
        let Some(&low) = z.first() else {
            return Self {
                levels: vec![top, top + 1.0],
                volumes: vec![0.0, 0.0],
            };
        };
        #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
        let n = (((top - low) / step).ceil().max(1.0)) as usize;
        let mut levels = Vec::with_capacity(n + 1);
        let mut volumes = Vec::with_capacity(n + 1);
        for k in 0..=n {
            #[allow(clippy::cast_precision_loss)]
            let level = (low + step * k as f64).min(top.max(low));
            let v: f64 = z
                .iter()
                .take_while(|&&g| g < level)
                .map(|g| level - g)
                .sum();
            if levels.last().is_some_and(|&l| level <= l) {
                continue;
            }
            levels.push(level);
            volumes.push(v * cell_area);
        }
        if levels.len() < 2 {
            levels.push(low + step);
            volumes.push(z.iter().map(|g| (low + step - g).max(0.0)).sum::<f64>() * cell_area);
        }
        Self { levels, volumes }
    }

    /// The water held with the level at `level`, m³.
    #[must_use]
    pub fn volume(&self, level: f64) -> f64 {
        let (l, v) = (&self.levels, &self.volumes);
        if level <= l[0] {
            return 0.0;
        }
        let k = l.partition_point(|&x| x < level);
        if k >= l.len() {
            let n = l.len();
            let area = (v[n - 1] - v[n - 2]) / (l[n - 1] - l[n - 2]);
            return v[n - 1] + area * (level - l[n - 1]);
        }
        let f = (level - l[k - 1]) / (l[k] - l[k - 1]);
        v[k - 1] + f * (v[k] - v[k - 1])
    }

    /// Its tidal prism between the levels `low` and `high`, m³.
    #[must_use]
    pub fn prism(&self, low: f64, high: f64) -> f64 {
        self.volume(high) - self.volume(low)
    }
}

/// The unit's mean flow in over a step of `dt` s whose level goes from
/// `level0` to `level1`, m³/s (out where below 0).
#[must_use]
pub fn exchange(s: &Storage, level0: f64, level1: f64, dt: f64) -> f64 {
    (s.volume(level1) - s.volume(level0)) / dt
}

/// A unit's concentration after a step in which its water goes from `v0` to
/// `v1` m³, well mixed, with water coming in at the mouth's `c_mouth`
/// (water leaving takes its own and leaves it unchanged). An empty unit
/// takes the mouth's.
#[must_use]
pub fn mixed(c: f64, v0: f64, v1: f64, c_mouth: f64) -> f64 {
    if v1 <= 0.0 {
        return c_mouth;
    }
    if v1 > v0 {
        (c * v0.max(0.0) + c_mouth * (v1 - v0.max(0.0))) / v1
    } else {
        c
    }
}

/// Whether a parcel is in a unit's storage after a step of `dt` s with a mean
/// flow `q` m³/s into the unit: a stored parcel leaves with the share of the
/// unit's starting water `v_store` m³ that drains, `-q dt / v_store`.
/// A parcel in the fixed, well-mixed neighborhood of `v_near` m³ at the mouth
/// is captured with probability `1 - exp(-q dt / v_near)`. These differ:
/// drainage shrinks the store, whereas the near-mouth volume is held fixed
/// over the step and its tracer inventory decreases as water is captured.
/// One uniform draw. Rates and the near-mouth volume are constant over the
/// step; movement into or out of that neighborhood is resolved by the caller.
#[must_use]
pub fn switch(stored: bool, q: f64, v_near: f64, v_store: f64, dt: f64, rng: &mut Rng) -> bool {
    let share = |flow: f64, of: f64| {
        if flow > 0.0 && of > 0.0 {
            (flow * dt / of).min(1.0)
        } else if flow > 0.0 {
            1.0
        } else {
            0.0
        }
    };
    if stored {
        rng.uniform() >= share(-q, v_store)
    } else {
        let capture = if q > 0.0 && v_near > 0.0 {
            -(-q * dt / v_near).exp_m1()
        } else if q > 0.0 {
            1.0
        } else {
            0.0
        };
        rng.uniform() < capture
    }
}

/// Zero-parameter tidal-prism shoal conductance `G = A_bay * h_sill / L_conn`
/// (m²; `#289`, `ref:boon1975`, `ref:fischer1979`), weighting open-water shoal
/// exchange across connecting channels without fitted coefficients.
#[must_use]
pub fn shoal_prism_conductance(area_m2: f64, sill_depth_m: f64, connector_length_m: f64) -> f64 {
    if !area_m2.is_finite()
        || !sill_depth_m.is_finite()
        || !connector_length_m.is_finite()
        || area_m2 <= 0.0
        || sill_depth_m <= 0.0
        || connector_length_m <= 0.0
    {
        return 0.0;
    }
    area_m2 * sill_depth_m / connector_length_m
}

/// Exact mass-conserving, constancy-preserving two-compartment exchange step for an
/// off-channel tidal-trapping shoal capacitor at fixed host volumes (`#289`, `ref:boon1975`):
/// updates `(channel_salinity, shoal_salinity)` over `dt_s` under tidal-prism pumping
/// `0.5 * |area_m2 * dz_dt * share|` plus residual shear/wind turnover `shoal_volume / tau_s`.
///
/// Uses the exact two-box exponential relaxation toward the volume-weighted equilibrium
/// `(V_ch * S_ch + V_sh * S_sh) / (V_ch + V_sh)`, guaranteeing:
/// 1. Exact inventory conservation `V_ch * S_ch' + V_sh * S_sh' == V_ch * S_ch + V_sh * S_sh`;
/// 2. Exact constancy preservation (`S_ch == S_sh => S_ch' == S_sh'`);
/// 3. Unconditional discrete maximum principle (`min(S_ch, S_sh) <= S' <= max(S_ch, S_sh)`).
#[must_use]
#[allow(clippy::too_many_arguments)]
pub fn step_shoal_capacitor(
    channel_vol_m3: f64,
    channel_sal: f64,
    shoal_area_m2: f64,
    shoal_bed_m: f64,
    z_prev_m: f64,
    z_now_m: f64,
    shoal_sal: f64,
    tau_s: f64,
    share: f64,
    dt_s: f64,
) -> (f64, f64) {
    if !dt_s.is_finite()
        || dt_s <= 0.0
        || !channel_vol_m3.is_finite()
        || channel_vol_m3 <= 0.0
        || !shoal_area_m2.is_finite()
        || shoal_area_m2 <= 0.0
        || !tau_s.is_finite()
        || tau_s <= 0.0
        || !channel_sal.is_finite()
        || !shoal_sal.is_finite()
        || !z_prev_m.is_finite()
        || !z_now_m.is_finite()
    {
        return (channel_sal.max(0.0), shoal_sal.max(0.0));
    }
    let w = if share.is_finite() {
        share.clamp(0.0, 1.0)
    } else {
        0.0
    };
    let h_mean = (f64::midpoint(z_prev_m, z_now_m) - shoal_bed_m).max(0.35);
    let v_shoal = shoal_area_m2 * h_mean;
    let dv_prism = (w * shoal_area_m2 * (z_now_m - z_prev_m)).abs();
    let dv_bg = w * (v_shoal / tau_s) * dt_s;
    let dv_drive = 0.5 * dv_prism + dv_bg;
    let sc = channel_sal.max(0.0);
    let ss = shoal_sal.max(0.0);
    if dv_drive <= 0.0 || (sc - ss).abs() <= f64::EPSILON * sc.max(ss).max(1.0) {
        return (sc, ss);
    }
    let v_eq = (channel_vol_m3 * v_shoal) / (channel_vol_m3 + v_shoal);
    let dv_exch = -v_eq * (-dv_drive / v_eq).exp_m1();
    let m_flux = dv_exch * (sc - ss);
    let sc_new = ((channel_vol_m3 * sc - m_flux) / channel_vol_m3).max(0.0);
    let ss_new = ((v_shoal * ss + m_flux) / v_shoal).max(0.0);
    (sc_new, ss_new)
}

/// Coupled evolving-volume and salt-inventory fill/drain step `(V_ch', S_ch', V_sh', S_sh')`
/// when a side basin or harbour physically takes `dv_into_shoal_m3 > 0` from the channel
/// on rising water or returns `dv_into_shoal_m3 < 0` on falling water, followed by symmetric
/// exchange `dv_bg_m3` (`#289`, `ref:boon1975`).
///
/// Conserves both total water `V_ch' + V_sh' == V_ch + V_sh` and total salt
/// `V_ch' * S_ch' + V_sh' * S_sh' == V_ch * S_ch + V_sh * S_sh` while preserving
/// uniform concentration (`S_ch == S_sh => S_ch' == S_sh'`).
#[must_use]
pub fn step_shoal_fill_drain(
    channel_vol_m3: f64,
    channel_sal: f64,
    shoal_vol_m3: f64,
    shoal_sal: f64,
    dv_into_shoal_m3: f64,
    dv_bg_m3: f64,
) -> (f64, f64, f64, f64) {
    let vc0 = channel_vol_m3.max(1e-6);
    let vs0 = shoal_vol_m3.max(1e-6);
    let sc0 = channel_sal.max(0.0);
    let ss0 = shoal_sal.max(0.0);
    let dv = if dv_into_shoal_m3.is_finite() {
        dv_into_shoal_m3.clamp(-0.85 * vs0, 0.85 * vc0)
    } else {
        0.0
    };
    let (vc1, mut sc1, vs1, mut ss1) = if dv >= 0.0 {
        let vc_new = vc0 - dv;
        let vs_new = vs0 + dv;
        // Outgoing water from channel carries sc0 (channel concentration unchanged); shoal mixes incoming dv * sc0.
        let ss_fill = (vs0 * ss0 + dv * sc0) / vs_new;
        (vc_new, sc0, vs_new, ss_fill)
    } else {
        let ret = -dv;
        let vc_new = vc0 + ret;
        let vs_new = vs0 - ret;
        // Draining water from shoal carries ss0 (shoal concentration unchanged); channel mixes incoming ret * ss0.
        let sc_drain = (vc0 * sc0 + ret * ss0) / vc_new;
        (vc_new, sc_drain, vs_new, ss0)
    };
    let bg = if dv_bg_m3.is_finite() {
        dv_bg_m3.max(0.0)
    } else {
        0.0
    };
    if bg > 0.0 && (sc1 - ss1).abs() > f64::EPSILON * sc1.max(ss1).max(1.0) {
        let v_eq = (vc1 * vs1) / (vc1 + vs1);
        let dv_ex = -v_eq * (-bg / v_eq).exp_m1();
        let mf = dv_ex * (sc1 - ss1);
        sc1 = ((vc1 * sc1 - mf) / vc1).max(0.0);
        ss1 = ((vs1 * ss1 + mf) / vs1).max(0.0);
    }
    (vc1, sc1, vs1, ss1)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_plain_holds_its_area_times_the_depth_over_it() {
        // 100 cells of 100 m², half at 1.0 m and half at 1.5 m.
        let ground: Vec<f64> = (0..100)
            .map(|c| if c % 2 == 0 { 1.0 } else { 1.5 })
            .collect();
        let s = Storage::from_ground(&ground, 100.0, 2.5, 0.1);
        assert!(s.volume(0.9).abs() < f64::EPSILON);
        assert!((s.volume(1.2) - 50.0 * 100.0 * 0.2).abs() < 1e-6);
        assert!((s.volume(2.0) - (50.0 * 100.0 * 1.0 + 50.0 * 100.0 * 0.5)).abs() < 1e-6);
        // Above the table, its whole area.
        assert!((s.volume(3.0) - s.volume(2.5) - 100.0 * 100.0 * 0.5).abs() < 1e-6);
        assert!((s.prism(1.0, 2.0) - s.volume(2.0)).abs() < 1e-9);
        assert!(s.levels.windows(2).all(|w| w[1] > w[0]));
    }

    #[test]
    fn water_in_is_the_mouths_and_water_out_leaves_its_own() {
        let c = mixed(10.0, 100.0, 300.0, 40.0);
        assert!((c - (10.0 * 100.0 + 40.0 * 200.0) / 300.0).abs() < 1e-12);
        assert!((mixed(c, 300.0, 50.0, 0.0) - c).abs() < 1e-12);
        assert!((mixed(5.0, 0.0, 10.0, 7.0) - 7.0).abs() < 1e-12);
    }

    #[test]
    fn fixed_near_water_uptake_matches_the_continuous_mass_balance() {
        // A fixed, well-mixed 1,000 m³ neighborhood supplies 10 m³/s of
        // unlabelled replacement water while a filling marsh takes its water.
        // Its original dye mass solves dM/dt = -Q M/V: after 100 s, the
        // marsh has captured 1-exp(-1), regardless of how that time is split.
        let (n, q, near, total) = (50_000, 10.0_f64, 1_000.0, 100.0);
        let expected = 1.0 - (-q * total / near).exp();
        for steps in [1, 4, 20] {
            let dt = total / f64::from(steps);
            let mut rng = Rng::new(13_401);
            let mut stored = vec![false; n];
            for _ in 0..steps {
                for parcel in &mut stored {
                    *parcel = switch(*parcel, q, near, 1_000.0, dt, &mut rng);
                }
            }
            let captured = stored.iter().filter(|&&p| p).count() as f64 / n as f64;
            assert!(
                (captured - expected).abs() < 0.008,
                "{steps} steps: captured {captured}, mass balance {expected}"
            );
        }
    }

    #[test]
    fn a_draining_store_releases_its_volume_fraction_without_exponential_bias() {
        // A shrinking, well-mixed pool differs from a fixed-volume turnover:
        // concentration stays constant, so retained mass is V(t)/V(0).
        let (n, q, initial, total) = (50_000, -10.0, 1_000.0, 80.0);
        for steps in [1, 4, 16] {
            let dt = total / f64::from(steps);
            let mut rng = Rng::new(13_402);
            let mut stored = vec![true; n];
            for k in 0..steps {
                let held = initial + q * dt * f64::from(k);
                for parcel in &mut stored {
                    *parcel = switch(*parcel, q, 1_000.0, held, dt, &mut rng);
                }
            }
            let retained = stored.iter().filter(|&&p| p).count() as f64 / n as f64;
            assert!(
                (retained - 0.2).abs() < 0.008,
                "{steps} steps: retained {retained}, volume fraction 0.2"
            );
            let held = initial + q * total;
            for parcel in &mut stored {
                *parcel = switch(*parcel, q, 1_000.0, held, held / -q, &mut rng);
            }
            assert!(
                stored.iter().all(|&p| !p),
                "an empty pool retains no parcels"
            );
        }
    }

    #[test]
    fn parcels_go_in_and_come_out_as_the_water_does() {
        // A marsh of 1e5 m³ beside 1e6 m³ of water at its mouth, filled over 6 h and drained over the next 6.
        let s = Storage {
            levels: vec![0.0, 1.0],
            volumes: vec![0.0, 1e5],
        };
        let mut rng = Rng::new(134);
        let n = 20_000;
        let mut stored = vec![false; n];
        let dt = 60.0;
        let mut most = 0;
        for k in 0..720 {
            let level = |t: f64| (std::f64::consts::PI * t / 43_200.0).sin().max(0.0);
            let (t0, t1) = (dt * f64::from(k), dt * f64::from(k + 1));
            let q = exchange(&s, level(t0), level(t1), dt);
            let v_store = s.volume(level(t0));
            for p in &mut stored {
                *p = switch(*p, q, 1e6, v_store, dt, &mut rng);
            }
            most = most.max(stored.iter().filter(|&&p| p).count());
        }
        // At high water the marsh holds a tenth of the water that was at its mouth (less what
        // went in twice); at low water it holds none.
        #[allow(clippy::cast_precision_loss)]
        let share = most as f64 / n as f64;
        assert!((share - 0.095).abs() < 0.01, "{share}");
        assert_eq!(stored.iter().filter(|&&p| p).count(), 0);
    }

    #[test]
    fn shoal_conductance_and_capacitor_conserve_salt_to_machine_precision() {
        let g_a = shoal_prism_conductance(38.0e6, 2.2, 3_100.0);
        let g_b = shoal_prism_conductance(19.0e6, 1.7, 3_600.0);
        let w = g_a / (g_a + g_b);
        assert!((w - 0.750_4).abs() < 1e-3);

        let v_ch = 5.0e6;
        let area_sh = 38.0e6;
        let bed_sh = -1.5;
        let z0 = 0.5;
        let z1 = 0.8;
        let v_sh = area_sh * (f64::midpoint(z0, z1) - bed_sh);
        let (sc0, ss0) = (12.0, 8.5);
        let m_before = v_ch * sc0 + v_sh * ss0;
        let (sc1, ss1) = step_shoal_capacitor(
            v_ch, sc0, area_sh, bed_sh, z0, z1, ss0, 10_800.0, 0.6, 900.0,
        );
        let m_after = v_ch * sc1 + v_sh * ss1;
        assert!(((m_after - m_before) / m_before).abs() < 1e-14);
        assert!(sc1 < sc0 && ss1 > ss0 && sc1 > ss1);

        // Constancy preservation: equal channel and shoal salinity NEVER creates a false difference!
        let (sc_eq, ss_eq) = step_shoal_capacitor(
            v_ch, 10.0, area_sh, bed_sh, z0, z1, 10.0, 10_800.0, 0.8, 900.0,
        );
        assert_eq!(sc_eq, 10.0);
        assert_eq!(ss_eq, 10.0);

        // Coupled evolving-volume fill/drain conserves water, salt, and uniform salinity simultaneously!
        let (vc_f, sc_f, vs_f, ss_f) =
            step_shoal_fill_drain(5.0e6, 10.0, 8.0e6, 10.0, 1.2e6, 3.0e5);
        assert!((vc_f + vs_f - 13.0e6).abs() < 1e-9);
        assert!((sc_f - 10.0).abs() < 1e-14 && (ss_f - 10.0).abs() < 1e-14);
        let (vc_g, sc_g, vs_g, ss_g) = step_shoal_fill_drain(5.0e6, 18.0, 8.0e6, 6.0, 1.2e6, 3.0e5);
        let m0_g = 5.0e6 * 18.0 + 8.0e6 * 6.0;
        let m1_g = vc_g * sc_g + vs_g * ss_g;
        assert!(((m1_g - m0_g) / m0_g).abs() < 1e-14);
    }
}
