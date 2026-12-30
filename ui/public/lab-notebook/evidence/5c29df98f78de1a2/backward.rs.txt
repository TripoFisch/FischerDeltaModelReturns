//! Water traced backward through the network (issue #196; `crate::backtrace`).
//!
//! The flow reversed: each channel's velocity and flow, and each link's,
//! change sign; the exports and withdrawals, which only take water out, are
//! none; and the inflows from outside become ways out. So the routing that
//! carries a parcel forward (`route`, the pools in `advance`) carries it back:
//! at a junction it goes up one of the ways water came in, in proportion to
//! its flow, a pool's inflow included; from a pool, out at the rate water
//! came in. Where it leaves by an inflow (`Fate::Inflow`) or the sea boundary
//! it has found its source; across a join to another reach it is handed on
//! (`take_handed`), as forward.

#[allow(clippy::wildcard_imports)]
use super::*;
use crate::backtrace::{Arrival, Source};

impl NetworkTracer {
    /// The conditions at `t` with the flow reversed.
    pub(super) fn back_conditions(&self, t: f64) -> Option<Now> {
        self.conditions(t).map(|mut n| {
            for v in [
                &mut n.u_up,
                &mut n.u_down,
                &mut n.q_up,
                &mut n.q_down,
                &mut n.link_flow,
            ] {
                for x in v.iter_mut() {
                    *x = -*x;
                }
            }
            n.export.fill(0.0);
            n.withdrawal.fill(0.0);
            n.back = true;
            n
        })
    }

    /// Run back in time to `t` (< now), in steps of at most a minute: where
    /// the water at each parcel was before. Weathering, settling and the
    /// balance are not kept backward (a conservative tracer). A parcel that
    /// reaches a source is booked there (`take_came_from`); one crossing a
    /// join is handed on (`take_handed`) at the end of its step.
    pub fn step_back_to(&mut self, t: f64) {
        self.back = true;
        while self.time > t {
            let dt = -self.pool_step((t - self.time).max(-MAX_DT));
            let end = self.time - dt;
            let Some(mut now) = self.back_conditions(self.time - dt / 2.0) else {
                self.time = end;
                continue;
            };
            now.set_pool_motion(&self.nodes, self.time, end);
            let k = self.dispersion;
            for i in 0..self.parcels.len() {
                let p = self.parcels[i];
                if matches!(p.place, Place::Gone(_)) {
                    continue;
                }
                let place = self.advance(p.place, dt, &now, k);
                if let Place::Gone(fate) = place {
                    if let Some(via) = fate.via() {
                        self.handed.push(Handed {
                            via,
                            t: end,
                            mass: p.mass,
                            weathering: p.weathering,
                            bound: p.bound,
                        });
                    } else {
                        // Reversed, nothing is exported or withdrawn: only
                        // the sea and the inflows are sources.
                        let source = match fate {
                            Fate::Inflow(i) => Source::Inflow(i),
                            _ => Source::Sea,
                        };
                        self.came_from.push(Arrival {
                            source,
                            t: end,
                            mass: p.mass,
                            tag: p.weathering.visits.tag,
                        });
                    }
                }
                // Shown from now on, wherever it was released.
                self.parcels[i] = Parcel {
                    place,
                    born: p.born.min(end),
                    ..p
                };
            }
            self.time = end;
        }
    }

    /// Set the clock (no parcel moves): to start a backward run from a later time.
    pub fn set_time(&mut self, t: f64) {
        self.time = t;
    }

    /// Parcels traced back to their source since the last call.
    pub fn take_came_from(&mut self) -> Vec<Arrival> {
        std::mem::take(&mut self.came_from)
    }

    /// The mass of the parcels in the water, whenever released, kg.
    #[must_use]
    pub fn mass_in_water(&self) -> f64 {
        self.parcels
            .iter()
            .filter(|p| !matches!(p.place, Place::Gone(_)))
            .map(|p| p.mass)
            .sum()
    }

    /// Take in a parcel at junction or pool `i` (the number of junctions
    /// plus the pool's index), now: at a junction as `take_parcel`, in a
    /// pool well mixed.
    pub fn take_parcel_at(&mut self, i: usize, mass: f64, weathering: Weathering) {
        if i < self.topo.nodes {
            self.take_parcel(i, mass, weathering);
            return;
        }
        if i - self.topo.nodes < self.topo.pools {
            self.balance.released += mass;
            self.parcels.push(Parcel {
                place: Place::Pool(i - self.topo.nodes),
                mass,
                born: self.time - 1e-6,
                weathering: weathering.released_at(self.time),
                bound: false,
                on_bed: false,
                ashore: false,
            });
        }
    }

    /// Where outlet `k`'s pumps take water (`set_outlets`): its junction, or
    /// pool after the junctions.
    #[must_use]
    pub fn outlet_place(&self, k: usize) -> Option<usize> {
        self.outlet.iter().position(|o| *o == Some(k))
    }
}

#[cfg(test)]
mod tests {
    use super::super::tests::file;
    use super::*;
    use fdmr_math::fate::Weathering;

    /// Two rivers, 30 and 70 m³/s, come in at junctions 0 and 1 and meet at
    /// junction 2; 100 m³/s runs on down to junction 3, the sea. Channels
    /// 0 (0 to 2), 1 (1 to 2) and 2 (2 to 3), each 2 km, 200 m² in section.
    fn confluence() -> NetworkTracer {
        let topo = Topology {
            up: vec![0, 1, 2],
            down: vec![2, 2, 3],
            length: vec![2000.0; 3],
            nodes: 4,
            sea: vec![3],
            pools: 0,
            link_pool: vec![],
            link_node: vec![],
        };
        let mut t = NetworkTracer::new(topo, 0.0, 7, 5.0);
        let steps = 2 * 96 + 1;
        let per = |v: [f32; 3]| (0..steps).flat_map(|_| v).collect::<Vec<f32>>();
        let q = per([30.0, 70.0, 100.0]);
        t.load_channels(&file(
            0,
            steps,
            3,
            vec![
                ("flow_up", q.clone()),
                ("flow_down", q),
                ("area", per([200.0; 3])),
            ],
        ))
        .unwrap();
        let per4 = |v: [f32; 4]| (0..steps).flat_map(|_| v).collect::<Vec<f32>>();
        t.load_nodes(&file(
            0,
            steps,
            4,
            vec![
                ("inflow", per4([30.0, 70.0, 0.0, 0.0])),
                ("export", per4([0.0; 4])),
                ("withdrawal", per4([0.0; 4])),
                ("volume", per4([f32::NAN; 4])),
            ],
        ))
        .unwrap();
        t
    }

    #[test]
    fn water_traced_back_through_a_confluence_splits_by_the_rivers_flows() {
        // 4,000 parcels at the middle of the channel below the confluence at
        // noon on day two, traced back a day: each river's share is its share
        // of the flow, and the shares add up to the whole.
        let mut t = confluence();
        let at = 86_400.0 * 1.5;
        t.time = at;
        t.add_release(NetRelease {
            at: Place::Channel(2, 1000.0),
            start: at,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 4000,
        });
        t.step_back_to(at - 86_400.0);
        let came = t.take_came_from();
        let share = |n: usize| {
            came.iter()
                .filter(|a| a.source == Source::Inflow(n))
                .map(|a| a.mass)
                .sum::<f64>()
        };
        let (a, b) = (share(0), share(1));
        assert!((a - 0.3).abs() < 0.03, "first river {a}");
        assert!((b - 0.7).abs() < 0.03, "second river {b}");
        let total = a + b + t.mass_in_water();
        assert!((total - 1.0).abs() < 1e-9, "shares add up to {total}");
        // Each came in about (1 + 2 km) / 0.5 m/s after its river's own 2 km
        // at 0.15 or 0.35 m/s: never from the sea, which is downstream.
        assert!(came.iter().all(|a| a.source != Source::Sea));
        let first = came.iter().filter(|a| a.source == Source::Inflow(1));
        let lag: Vec<f64> = first.map(|a| at - a.t).collect();
        #[allow(clippy::cast_precision_loss)]
        let mean = lag.iter().sum::<f64>() / lag.len() as f64;
        let expected = 1000.0 / 0.5 + 2000.0 / 0.35;
        assert!(
            (mean / expected - 1.0).abs() < 0.1,
            "mean lag {mean} against {expected}"
        );
    }

    #[test]
    fn forward_then_back_finds_the_release() {
        // Round trip (#196): released in the first river, the cloud passes a
        // station below the confluence; traced back from there, the water
        // that came from the first river came in about when the release was.
        let mut t = confluence();
        t.add_release(NetRelease {
            at: Place::Channel(0, 0.0),
            start: 3600.0,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 2000,
        });
        // Its centre reaches 1 km down channel 2 after 2 km at 0.15 m/s and 1 km at 0.5 m/s.
        let arrive = 3600.0 + 2000.0 / 0.15 + 1000.0 / 0.5;
        t.step_to(arrive);
        let (el, fr) = t.parcels();
        let at: Vec<f32> = el
            .iter()
            .zip(&fr)
            .filter(|(e, _)| **e == 2)
            .map(|(_, f)| *f)
            .collect();
        #[allow(clippy::cast_precision_loss)]
        let centre = at.iter().sum::<f32>() / at.len() as f32;
        assert!(
            at.len() > 1000 && (centre - 0.5).abs() < 0.1,
            "the cloud at the station: {} parcels about {centre}",
            at.len()
        );
        let mut b = confluence();
        b.time = arrive;
        b.add_release(NetRelease {
            at: Place::Channel(2, 1000.0),
            start: arrive,
            duration: 0.0,
            mass: 1.0,
            weathering: Weathering::default(),
            parcels: 4000,
        });
        b.step_back_to(0.0);
        let from_first: Vec<f64> = b
            .take_came_from()
            .iter()
            .filter(|a| a.source == Source::Inflow(0))
            .map(|a| a.t)
            .collect();
        #[allow(clippy::cast_precision_loss)]
        let mean = from_first.iter().sum::<f64>() / from_first.len() as f64;
        assert!(
            (mean - 3600.0).abs() < 900.0,
            "came in at {mean}, released at 3600"
        );
    }
}
