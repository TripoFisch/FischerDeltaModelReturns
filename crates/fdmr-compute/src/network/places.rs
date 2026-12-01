//! Uptake by place (#32): the kind of place each channel and pool is (a
//! channel, a tidal wetland, a flooded island, ...), given by the region, at
//! which a substance is taken up at its own areal rate; burial of what settles
//! in a pool; skimming of what floats; and each element's concentration, for
//! what lives there.

#[allow(clippy::wildcard_imports)]
use super::*;

impl NetworkTracer {
    /// The kind of place every channel is, and each pool's, in pool order: an
    /// index below `PLACE_TYPES` into a substance's areal rates, or a negative
    /// number for none (nothing is taken up there).
    pub fn set_places(&mut self, channel: i32, pools: &[i32]) {
        let kind = |k: i32| usize::try_from(k).ok().filter(|&k| k < PLACE_TYPES);
        self.channel_kind = kind(channel);
        self.pool_kinds = pools.iter().map(|&k| kind(k)).collect();
    }

    /// Burial of what has settled in a pool, 1/s (`fdmr_math::fate::burial_rate`).
    pub fn set_burial(&mut self, rate: f64) {
        self.burial = if rate.is_finite() { rate.max(0.0) } else { 0.0 };
    }

    /// Skimming of what floats, 1/s, until set again (`fdmr_math::fate::skim_rate`).
    pub fn set_skim(&mut self, rate: f64) {
        self.skim = if rate.is_finite() { rate.max(0.0) } else { 0.0 };
    }

    /// A pool's depth now, m: its volume over its water surface (`set_pool_areas`).
    pub(super) fn pool_depth(&self, q: usize, now: &Now) -> Option<f64> {
        let a = self.pool_area.get(q).copied().filter(|a| *a > 0.0)?;
        Some(now.pool_volume.get(q).copied()?.max(0.0) / a)
    }

    /// A channel's depth now, m: its cross-section over its width.
    pub(super) fn channel_depth(&self, c: usize, now: &Now) -> Option<f64> {
        let w = self.widths.get(c).copied().filter(|w| *w > 0.0)?;
        Some(now.volume[c] / self.topo.length[c].max(1.0) / w)
    }

    /// The kind of place a parcel is in and the water's depth there, if the
    /// region gives the kind and the depth is known.
    pub(super) fn kind_and_depth(&self, place: Place, now: &Now) -> Option<(usize, f64)> {
        match place {
            Place::Channel(c, _) => Some((self.channel_kind?, self.channel_depth(c, now)?)),
            Place::Pool(q) => Some((
                self.pool_kinds.get(q).copied().flatten()?,
                self.pool_depth(q, now)?,
            )),
            Place::Gone(_) => None,
        }
    }

    /// The water's speed where a parcel is, m/s: a channel's mean; still in a pool.
    pub(super) fn speed_at(place: Place, now: &Now) -> f64 {
        match place {
            Place::Channel(c, _) => f64::midpoint(now.u_up[c].abs(), now.u_down[c].abs()),
            Place::Pool(_) | Place::Gone(_) => 0.0,
        }
    }

    /// Each channel's then each pool's concentration of `part` now, kg/m³ (a
    /// count per m³ for bacteria): what is in the water there over its volume.
    /// Bound parcels count only for the whole carrier, not `Part::Dissolved`.
    #[must_use]
    pub fn element_concentration(&self, part: Part) -> Vec<f64> {
        let n = self.topo.up.len();
        let mut mass = vec![0.0; n + self.topo.pools];
        let Some(now) = self.conditions(self.time) else {
            return mass;
        };
        for p in self.parcels.iter().filter(|p| p.born <= self.time) {
            if p.on_bed || p.ashore || (part == Part::Dissolved && p.bound) {
                continue;
            }
            let m = p.mass * p.weathering.share(part, self.time);
            match p.place {
                Place::Channel(c, _) => mass[c] += m,
                Place::Pool(q) => mass[n + q] += m,
                Place::Gone(_) => {}
            }
        }
        for (e, m) in mass.iter_mut().enumerate() {
            let v = if e < n {
                now.volume[e]
            } else {
                now.pool_volume.get(e - n).copied().unwrap_or(0.0)
            };
            *m = if v > 0.0 { *m / v } else { 0.0 };
        }
        mass
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// One channel, 1000 m long, 10 m wide, 1 m deep (area 10 m²), carrying `q` m³/s.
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
        let mut t = NetworkTracer::new(topo, 0.0, 5, 0.0);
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
        t
    }

    #[allow(clippy::large_types_passed_by_value)]
    fn release(t: &mut NetworkTracer, w: Weathering) {
        t.add_release(NetRelease {
            at: Place::Channel(0, 1.0),
            start: 0.0,
            duration: 0.0,
            mass: 10.0,
            weathering: w,
            parcels: 200,
        });
    }

    #[test]
    fn a_place_takes_up_at_its_areal_rate_over_the_depth() {
        // 1e-5 m/s over 1 m of water: 1e-5 /s, so after 3600 s, 1 - e^-0.036.
        let mut t = channel(0.5);
        t.set_places(0, &[]);
        let mut w = Weathering::default();
        w.areal[0] = 1e-5;
        release(&mut t, w);
        t.step_to(3_600.0);
        let b = t.balance();
        let want = 10.0 * (1.0 - (-0.036f64).exp());
        assert!((b.uptake - want).abs() < 1e-6, "{} {want}", b.uptake);
        assert!((b.in_water + b.uptake - 10.0).abs() < 1e-9);
        // A place the region gives no kind takes nothing.
        let mut u = channel(0.5);
        release(&mut u, w);
        u.step_to(3_600.0);
        assert!(u.balance().uptake.abs() < 1e-12);
    }

    #[test]
    fn skimmers_take_what_floats() {
        let mut t = channel(0.5);
        t.set_skim(1e-4);
        release(
            &mut t,
            Weathering {
                floats: true,
                ..Weathering::default()
            },
        );
        t.step_to(3_600.0);
        let b = t.balance();
        let want = 10.0 * (1.0 - (-0.36f64).exp());
        assert!((b.recovered - want).abs() < 1e-6, "{b:?}");
        assert!((b.in_water + b.recovered - 10.0).abs() < 1e-9);
    }

    #[test]
    fn a_boom_holds_until_the_current_beats_it() {
        // 0.05 m/s under a 0.35 m/s boom: held where it was released.
        let mut t = channel(0.5);
        release(
            &mut t,
            Weathering {
                floats: true,
                boom: 0.35,
                ..Weathering::default()
            },
        );
        t.step_to(3_600.0);
        assert!(t.parcels.iter().all(|p| p.place == Place::Channel(0, 1.0)));
        // 0.5 m/s: it escapes and is carried off.
        let mut u = channel(5.0);
        release(
            &mut u,
            Weathering {
                floats: true,
                boom: 0.35,
                ..Weathering::default()
            },
        );
        u.step_to(600.0);
        assert!(u.parcels.iter().all(|p| !p.weathering.held(0.0)));
        assert!(u.parcels.iter().all(|p| p.place != Place::Channel(0, 1.0)));
    }

    #[test]
    fn bound_parcels_settle_in_a_pool_and_are_buried() {
        // A pool of 2e6 m³ over 1e6 m², 2 m deep, still: ws 1e-3 m/s settles
        // at 5e-4 /s, nearly all within 3 h; then buried at 1e-4 /s.
        let mut t = super::super::tests::with_pool(1.0e6, 0.0);
        t.set_settling(1e-3);
        t.set_burial(1e-4);
        for _ in 0..400 {
            t.parcels.push(Parcel {
                place: Place::Pool(0),
                mass: 0.025,
                born: 0.0,
                weathering: Weathering::default().released_at(0.0),
                bound: true,
                on_bed: false,
                ashore: false,
            });
        }
        t.step_to(3.0 * 3_600.0);
        let b = t.balance();
        assert!(b.on_bed > 0.9 * (b.on_bed + b.in_water), "{b:?}");
        assert!(b.buried > 0.0);
        let total = b.in_water + b.on_bed + b.buried;
        assert!((total - 10.0).abs() < 1e-9, "{b:?}");
    }

    #[test]
    fn element_concentration_is_mass_over_volume() {
        let mut t = channel(0.0);
        release(&mut t, Weathering::default());
        t.step_to(60.0);
        let c = t.element_concentration(Part::Carrier);
        assert!((c[0] - 10.0 / 10_000.0).abs() < 1e-12, "{c:?}");
    }
}
