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

/// Exact mass-conserving step for an off-channel tidal-trapping shoal capacitor
/// (`#289`, `ref:boon1975`): updates `(channel_salinity, shoal_salinity)` over
/// `dt_s` under tidal-prism pumping `area_m2 * dz_dt * share` plus residual
/// shear/wind turnover `shoal_volume / tau_s`.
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
        || channel_vol_m3 <= 0.0
        || shoal_area_m2 <= 0.0
        || tau_s <= 0.0
    {
        return (channel_sal.max(0.0), shoal_sal.max(0.0));
    }
    let w = share.clamp(0.0, 1.0);
    let h_prev = (z_prev_m - shoal_bed_m).max(0.35);
    let v_shoal = shoal_area_m2 * h_prev;
    let dz_dt = (z_now_m - z_prev_m) / dt_s;
    let dv_prism = w * shoal_area_m2 * dz_dt * dt_s;
    let dv_bg = (w * (v_shoal / tau_s) * dt_s)
        .min(0.25 * channel_vol_m3)
        .min(0.25 * v_shoal);
    let sc = channel_sal.max(0.0);
    let ss = shoal_sal.max(0.0);
    let m_flux = if dv_prism >= 0.0 {
        let take = dv_prism.min(0.35 * channel_vol_m3);
        (take + dv_bg) * sc - dv_bg * ss
    } else {
        let give = (-dv_prism).min(0.35 * v_shoal);
        dv_bg * sc - (give + dv_bg) * ss
    };
    let sc_new = ((channel_vol_m3 * sc - m_flux) / channel_vol_m3).max(0.0);
    let ss_new = ((v_shoal * ss + m_flux) / v_shoal).max(0.0);
    (sc_new, ss_new)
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
        let v_sh = area_sh * (z0 - bed_sh);
        let (sc0, ss0) = (12.0, 8.5);
        let m_before = v_ch * sc0 + v_sh * ss0;
        let (sc1, ss1) = step_shoal_capacitor(
            v_ch, sc0, area_sh, bed_sh, z0, 0.8, ss0, 10_800.0, 0.6, 900.0,
        );
        let m_after = v_ch * sc1 + v_sh * ss1;
        assert!(((m_after - m_before) / m_before).abs() < 1e-14);
    }
}
