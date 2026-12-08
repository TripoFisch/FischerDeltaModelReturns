//! Banks (#32): each channel's bank type, given by the region, and the rate
//! at which a floating parcel meets its channel's banks. What happens at a
//! meeting (whether it strands, how long it stays) is the substance's, per
//! bank type (`fdmr_math::fate::Shore`).

#[allow(clippy::wildcard_imports)]
use super::*;
use fdmr_math::fate;

impl NetworkTracer {
    /// Each channel's bank type, in channel order: an index below
    /// `BANK_TYPES` into a floating substance's shores, or a negative number
    /// for a channel whose banks are not typed (nothing strands there).
    pub fn set_banks(&mut self, types: &[i32]) {
        self.banks = types
            .iter()
            .map(|&t| usize::try_from(t).ok().filter(|&t| t < BANK_TYPES))
            .collect();
    }

    /// Each channel's Manning's n, in channel order: with its depth and speed,
    /// its shear velocity, and so its lateral mixing (`banks_now`). The bed's,
    /// where a bank type's own n is given (`set_bank_manning`).
    pub fn set_manning(&mut self, n: &[f64]) {
        self.manning = n.to_vec();
    }

    /// Each bank type's Manning's n, by its index (substances/banks.toml,
    /// #139): a typed channel's n is then its bed's and its banks' by the
    /// wetted perimeter each takes (`fate::composite_manning`). NaN, or a type
    /// not given: the channel's own n alone.
    pub fn set_bank_manning(&mut self, n: &[f64]) {
        self.bank_manning = n.to_vec();
    }

    /// The water in channel `c` at `t`, for working out a release's rates:
    /// its mean speed, m/s, its depth, m (its cross-section over its width),
    /// and its temperature, °C, and salinity where the quality fields are
    /// loaded. NaN for what is not known.
    #[must_use]
    pub fn water_at(&self, c: usize, t: f64) -> [f64; 4] {
        let mut out = [f64::NAN; 4];
        if let Some(now) = self.conditions(t) {
            if c < now.volume.len() {
                out[0] = f64::midpoint(now.u_up[c].abs(), now.u_down[c].abs());
                if let Some(w) = self.widths.get(c) {
                    out[1] = now.volume[c] / self.topo.length[c].max(1.0) / w.max(1.0);
                }
            }
        }
        for (k, name) in [(2, "temperature"), (3, "salinity")] {
            if let Some(v) = self.quality.at(t, name).and_then(|v| v.get(c).copied()) {
                out[k] = v;
            }
        }
        out
    }

    /// The water in every channel at `t`, for the rates along a parcel's
    /// path (#137): the quality fields' temperature, salinity and suspended
    /// sediment where they are loaded (None where not).
    pub(super) fn quality_now(&self, t: f64) -> QualityNow {
        QualityNow {
            temperature: self.quality.at(t, "temperature"),
            salinity: self.quality.at(t, "salinity"),
            ssc: self.quality.at(t, "ssc"),
        }
    }

    /// The water where a parcel is now (#137): a channel's temperature,
    /// salinity, suspended sediment, depth and mean speed; a pool's depth,
    /// its water still. NaN for what is not known.
    pub(super) fn water_here(&self, place: Place, now: &Now, q: &QualityNow) -> fate::Water {
        let pick = |v: &Option<Vec<f64>>, c: usize| {
            v.as_ref()
                .and_then(|v| v.get(c).copied())
                .unwrap_or(f64::NAN)
        };
        match place {
            Place::Channel(c, _) => fate::Water {
                temperature: pick(&q.temperature, c),
                salinity: pick(&q.salinity, c),
                ssc: pick(&q.ssc, c),
                depth: self.channel_depth(c, now).unwrap_or(f64::NAN),
                speed: Self::speed_at(place, now),
                wind: f64::NAN,
                dissolved_oxygen: f64::NAN,
            },
            Place::Pool(p) => fate::Water {
                depth: self.pool_depth(p, now).unwrap_or(f64::NAN),
                speed: 0.0,
                ..fate::Water::UNKNOWN
            },
            Place::Gone(_) => fate::Water::UNKNOWN,
        }
    }

    /// Channel `c`'s bank type, if it has one.
    pub(super) fn bank(&self, c: usize) -> Option<usize> {
        self.banks.get(c).copied().flatten()
    }

    /// Each channel's rate of meeting its banks now, 1/s: 12 eps / w², eps the
    /// lateral mixing 0.6 d u* (Fischer et al. 1979, ref:fischer1979), u* by
    /// Manning's law from the channel's mean speed and depth
    /// (`fdmr_math::fate::bank_meeting_rate`). None unless the region gives bank
    /// types, Manning's n and widths for every channel.
    pub(super) fn banks_now(&self, now: &Now) -> Option<Vec<f64>> {
        let n = self.topo.length.len();
        if self.banks.len() != n || self.manning.len() != n || self.widths.len() != n {
            return None;
        }
        Some(
            (0..n)
                .map(|c| {
                    if self.banks[c].is_none() {
                        return 0.0;
                    }
                    let w = self.widths[c].max(1.0);
                    let d = now.volume[c] / self.topo.length[c].max(1.0) / w;
                    if d <= 0.01 {
                        return 0.0;
                    }
                    let u = f64::midpoint(now.u_up[c], now.u_down[c]);
                    let n_bank = self.banks[c]
                        .and_then(|t| self.bank_manning.get(t).copied())
                        .unwrap_or(f64::NAN);
                    let us = fate::manning_shear_velocity(
                        u,
                        d,
                        fate::composite_manning(self.manning[c], n_bank, w, d),
                    );
                    fate::bank_meeting_rate(w, fate::transverse_mixing(d, us))
                })
                .collect(),
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use fdmr_math::fate::Shore;

    /// One channel, 1000 m long, 10 m wide, 1 m deep (area 10 m²), carrying
    /// `q` m³/s, its banks of type 2.
    fn channel(q: f32) -> NetworkTracer {
        let topo = Topology {
            up: vec![0],
            down: vec![1],
            length: vec![1_000.0],
            nodes: 2,
            sea: vec![],
            pools: 0,
            link_pool: vec![],
            link_node: vec![],
        };
        let mut t = NetworkTracer::new(topo, 0.0, 3, 0.0);
        let steps = 400u32;
        let v = |x: f32| vec![x; steps as usize];
        t.load_channels(&super::super::tests::file(
            0,
            steps,
            1,
            vec![("flow_up", v(q)), ("flow_down", v(q)), ("area", v(10.0))],
        ))
        .unwrap();
        t.set_widths(&[10.0]);
        t.set_manning(&[0.03]);
        t.set_banks(&[2]);
        t
    }

    fn floating(shore: Shore) -> Weathering {
        let mut shores = [Shore::default(); BANK_TYPES];
        shores[2] = shore;
        Weathering {
            floats: true,
            shores,
            ..Weathering::default()
        }
    }

    #[allow(clippy::large_types_passed_by_value)]
    fn release(t: &mut NetworkTracer, w: Weathering) {
        t.add_release(NetRelease {
            at: Place::Channel(0, 1.0),
            start: 0.0,
            duration: 0.0,
            mass: 10.0,
            weathering: w,
            parcels: 2_000,
        });
    }

    #[test]
    fn rates_follow_the_channels_temperature() {
        // Breaking down at 1/h at 20 C, theta 1.07, in a channel at 30 C: its
        // rate there is 1.07^10 /h (#137); without its law, the 1/h it was given.
        let run = |follows: bool| {
            let mut t = channel(0.0);
            t.load_quality(&super::super::tests::file(
                0,
                400,
                1,
                vec![("temperature", vec![30.0; 400])],
            ))
            .unwrap();
            let k20 = 1.0 / 3_600.0;
            let mut w = Weathering::decaying(Some(std::f64::consts::LN_2 / k20));
            if follows {
                w.laws.carrier = Some((k20, 1.07));
            }
            release(&mut t, w);
            t.step_to(3_600.0);
            t.balance().in_water
        };
        let want = 10.0 * (-(1.07f64.powi(10))).exp();
        assert!((run(true) - want).abs() < 1e-9, "{} {want}", run(true));
        assert!((run(false) - 10.0 * (-1f64).exp()).abs() < 1e-9);
    }

    #[test]
    fn floating_parcels_strand_at_the_meeting_rate() {
        // 0.1 m/s in 1 m of water, n 0.03: u* = 0.03 x 0.1 x 3.13 = 0.0094 m/s,
        // eps = 0.6 x 1 x u* = 0.0056 m²/s, meeting 12 eps / 100 = 6.8e-4 /s.
        let mut t = channel(1.0);
        release(
            &mut t,
            floating(Shore {
                stick: 0.5,
                refloat: 0.0,
            }),
        );
        t.step_to(600.0);
        let b = t.balance();
        let us = fate::manning_shear_velocity(0.1, 1.0, 0.03);
        let rate = 0.5 * fate::bank_meeting_rate(10.0, fate::transverse_mixing(1.0, us));
        let want = 10.0 * (1.0 - (-rate * 600.0).exp());
        assert!((b.ashore[2] - want).abs() < 0.35, "{} {want}", b.ashore[2]);
        assert!((b.in_water + b.ashore[2] - 10.0).abs() < 1e-9, "{b:?}");
        assert!((b.afloat - b.in_water).abs() < 1e-12);
    }

    #[test]
    fn a_rougher_bank_mixes_faster_by_its_share_of_the_wetted_perimeter() {
        // A marsh-edge bank (n 0.104) beside a bed of n 0.03, 10 m wide and 1 m
        // deep: the channel's n is the composite, and so are its u* and its rate.
        let mut t = channel(1.0);
        let mut bank_n = vec![f64::NAN; BANK_TYPES];
        bank_n[2] = 0.104;
        t.set_bank_manning(&bank_n);
        release(
            &mut t,
            floating(Shore {
                stick: 0.5,
                refloat: 0.0,
            }),
        );
        t.step_to(600.0);
        let n = fate::composite_manning(0.03, 0.104, 10.0, 1.0);
        assert!(n > 0.03 && n < 0.104);
        let us = fate::manning_shear_velocity(0.1, 1.0, n);
        let rate = 0.5 * fate::bank_meeting_rate(10.0, fate::transverse_mixing(1.0, us));
        let want = 10.0 * (1.0 - (-rate * 600.0).exp());
        let b = t.balance();
        assert!((b.ashore[2] - want).abs() < 0.4, "{} {want}", b.ashore[2]);
        // More than the bed's n alone would strand.
        let us0 = fate::manning_shear_velocity(0.1, 1.0, 0.03);
        let alone = 10.0
            * (1.0
                - (-0.5
                    * fate::bank_meeting_rate(10.0, fate::transverse_mixing(1.0, us0))
                    * 600.0)
                    .exp());
        assert!(want > alone + 0.5, "{want} {alone}");
    }

    #[test]
    fn refloating_balances_stranding() {
        // Strand at rate s, refloat at rate r: in the end r / (r + s) afloat.
        let mut t = channel(1.0);
        let us = fate::manning_shear_velocity(0.1, 1.0, 0.03);
        let s = fate::bank_meeting_rate(10.0, fate::transverse_mixing(1.0, us));
        let r = s; // refloat half-life ln 2 / s
        release(
            &mut t,
            floating(Shore {
                stick: 1.0,
                refloat: (std::f64::consts::LN_2 / r) as f32,
            }),
        );
        t.step_to(8_000.0); // about 0.9 km downstream: still in the channel
        let b = t.balance();
        assert!((b.ashore[2] / 10.0 - 0.5).abs() < 0.06, "{b:?}");
    }

    #[test]
    fn what_does_not_float_or_has_no_typed_bank_never_strands() {
        let mut t = channel(1.0);
        release(&mut t, Weathering::default());
        t.step_to(600.0);
        assert!(t.balance().ashore.iter().all(|m| m.abs() < 1e-12));
        let mut u = channel(1.0);
        u.set_banks(&[-1]);
        release(
            &mut u,
            floating(Shore {
                stick: 1.0,
                refloat: 0.0,
            }),
        );
        u.step_to(600.0);
        assert!(u.balance().ashore.iter().all(|m| m.abs() < 1e-12));
    }
}
