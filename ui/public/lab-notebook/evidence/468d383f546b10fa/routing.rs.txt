//! How water and what it carries move through the network (#83): the
//! conditions at a moment, the way out of a junction or pool, and a
//! parcel's or particle's move along a channel.

#[allow(clippy::wildcard_imports)]
use super::*;

impl Now {
    fn wait_for_exit(&self, pool: usize, left: f64, out: f64, draw: f64) -> f64 {
        let (end, rate) = self
            .pool_motion
            .get(pool)
            .copied()
            .unwrap_or((self.pool_volume[pool], 0.0));
        let v = end - rate * left;
        if v <= 0.0 {
            return f64::INFINITY;
        }
        residence(v, rate, out, draw)
    }

    /// Use the actual stored water at both ends, in the direction of
    /// travel. Outward flow stays at the midpoint rate during the move.
    pub(super) fn set_pool_motion(&mut self, nodes: &Series, from: f64, to: f64) {
        let count = self.pool_volume.len();
        if count == 0
            || (from - to).abs() <= f64::EPSILON
            || !nodes.covered(from)
            || !nodes.covered(to)
        {
            return;
        }
        let (Some(a), Some(b)) = (nodes.at(from, "volume"), nodes.at(to, "volume")) else {
            return;
        };
        let dt = (to - from).abs();
        let first = a.len() - count;
        self.pool_motion = a[first..]
            .iter()
            .zip(&b[first..])
            .enumerate()
            .map(|(p, (&v0, &v1))| {
                if v0.is_finite() && v1.is_finite() && v0 >= 0.0 && v1 >= 0.0 {
                    (v1, (v1 - v0) / dt)
                } else {
                    (self.pool_volume[p], 0.0)
                }
            })
            .collect();
    }
}

/// Time to the next departure from a perfectly mixed pool. Draw the
/// integrated exit rate from a unit exponential. With V(t) = v + rate*t
/// and constant outflow q, integrate q/V and invert. A late arrival
/// uses only the portion of the water trajectory still ahead of it.
fn residence(v: f64, rate: f64, q: f64, uniform: f64) -> f64 {
    let hazard = -(-uniform).ln_1p();
    if rate == 0.0 {
        hazard * v / q
    } else {
        (hazard * rate / q).exp_m1() * v / rate
    }
}

impl NetworkTracer {
    /// A move may straddle a missing file. Use the usual midpoint rule
    /// on each supported piece without extending sampled pool transfers
    /// through the gap. Keep ordinary time increments bit-for-bit intact.
    pub(super) fn pool_step(&self, delta: f64) -> f64 {
        if self.topo.pools == 0 {
            return delta;
        }
        let end = self.time + delta;
        let stop = self.nodes.stop_at_gap(self.time, end);
        let stop = self.links.stop_at_gap(self.time, stop);
        if stop.to_bits() == end.to_bits() {
            delta
        } else {
            stop - self.time
        }
    }

    /// Show the flow as net flow (`true`: the flow particles move on the flow
    /// with the tides filtered out) or moment by moment (`false`). Parcels
    /// always move with the real, instant flow. The filtered copies are built
    /// on first use and again after more days are loaded.
    pub fn set_net_flow(&mut self, on: bool) {
        let (c, n, l) = (&self.channels, &self.nodes, &self.links);
        self.net
            .set(on, || [c.tidal_mean(), n.tidal_mean(), l.tidal_mean()]);
    }

    /// The conditions the parcels move in: the real flow at `t`.
    pub(super) fn conditions(&self, t: f64) -> Option<Now> {
        self.conditions_in(t, &self.channels, &self.nodes, &self.links)
    }

    /// The conditions the flow particles move in: the real flow, or in
    /// net-flow mode the tidally filtered flow.
    pub(super) fn particle_conditions(&self, t: f64) -> Option<Now> {
        match self.net.active() {
            Some([c, n, l]) => self.conditions_in(t, c, n, l),
            None => self.conditions(t),
        }
    }

    pub(super) fn conditions_in(
        &self,
        t: f64,
        channels: &Series,
        nodes: &Series,
        links: &Series,
    ) -> Option<Now> {
        let (q_up, q_down, area) = (
            channels.at(t, "flow_up")?,
            channels.at(t, "flow_down")?,
            channels.at(t, "area")?,
        );
        let n = self.topo.nodes;
        // A held row cannot supply a withdrawal or a stale routing choice.
        // Preserve the existing channel-only fallback with no node data.
        let missing = self.topo.pools != 0 && !nodes.covered(t);
        let node_at = |name: &str| if missing { None } else { nodes.at(t, name) };
        let (export, withdrawal, volume) =
            match (node_at("export"), node_at("withdrawal"), node_at("volume")) {
                (Some(e), Some(w), Some(v)) => (e, w, v),
                _ => (
                    vec![0.0; n + self.topo.pools],
                    vec![0.0; n + self.topo.pools],
                    vec![f64::NAN; n + self.topo.pools],
                ),
            };
        let link_flow = if missing || !links.covered(t) {
            None
        } else {
            links.at(t, "flow")
        }
        .unwrap_or_else(|| vec![0.0; self.topo.link_pool.len()]);
        let inflow = node_at("inflow").map_or_else(
            || vec![0.0; n + self.topo.pools],
            |v| {
                v.into_iter()
                    .map(|q| if q.is_finite() { q } else { 0.0 })
                    .collect()
            },
        );
        let u = |q: &Vec<f64>| -> Vec<f64> {
            q.iter()
                .zip(&area)
                .map(|(q, a)| if *a > 0.0 { q / a } else { 0.0 })
                .collect()
        };
        Some(Now {
            u_up: u(&q_up),
            u_down: u(&q_down),
            volume: area
                .iter()
                .zip(&self.topo.length)
                .map(|(a, l)| a * l)
                .collect(),
            q_up,
            q_down,
            export,
            withdrawal,
            pool_motion: Vec::new(),
            pool_volume: volume[n..]
                .iter()
                .map(|v| if v.is_finite() { *v } else { 0.0 })
                .collect(),
            link_flow,
            inflow,
            back: false,
        })
    }

    /// Where something arriving at junction `n` goes next, chosen in proportion
    /// to the flow leaving each way, using `u`, a uniform random number in
    /// [0, 1). `None` if no water is leaving.
    pub(super) fn route(&self, now: &Now, n: usize, u: f64) -> Option<Place> {
        let mut ways: Vec<(Place, f64)> = Vec::new();
        let mut into_node = 0.0;
        for &(c, end) in &self.at_node[n] {
            // Flow leaving the junction into the channel.
            let q = match end {
                End::Up => now.q_up[c],
                End::Down => -now.q_down[c],
            };
            if q > 0.0 {
                let x = match end {
                    End::Up => 0.0,
                    End::Down => self.topo.length[c],
                };
                ways.push((Place::Channel(c, x), q));
            } else {
                into_node -= q;
            }
        }
        for &l in &self.links_at_node[n] {
            let into_pool = -now.link_flow[l];
            if into_pool > 0.0 {
                ways.push((Place::Pool(self.topo.link_pool[l]), into_pool));
            } else {
                into_node -= into_pool;
            }
        }
        if now.export[n] > 0.0 {
            ways.push((Place::Gone(self.exported(n)), now.export[n]));
        }
        // Traced backward, the water that came in from outside here is a way out.
        if now.back && now.inflow.get(n).copied().unwrap_or(0.0) > 0.0 {
            ways.push((Place::Gone(Fate::Inflow(n)), now.inflow[n]));
        }
        if now.withdrawal[n] > 0.0 {
            ways.push((Place::Gone(Fate::Diverted), now.withdrawal[n]));
        }
        if self.is_sea[n] {
            // At the sea boundary, whatever arrives and is not carried on goes out.
            let leaving: f64 = ways.iter().map(|w| w.1).sum();
            let out = into_node - leaving;
            if out > 0.0 {
                ways.push((Place::Gone(Fate::ToSea), out));
            }
        }
        match pick(u, &ways) {
            Some(Place::Channel(c, _)) if self.handed_channel.get(c).copied().unwrap_or(false) => {
                Some(Place::Gone(Fate::HandedOn(n)))
            }
            other => other,
        }
    }

    pub(super) fn advance(&mut self, place: Place, dt: f64, now: &Now, k: f64) -> Place {
        self.advance_using(place, dt, now, k, Stream::Parcel)
    }

    /// Move one thing for `dt` s under `now`. `k` is its dispersion (0 for flow particles).
    pub(super) fn advance_using(
        &mut self,
        mut place: Place,
        dt: f64,
        now: &Now,
        k: f64,
        stream: Stream,
    ) -> Place {
        let mut left = dt;
        // Thin cells can flush many times in a minute. Bound rapid
        // recirculation, keeping the previous limit on channel crossings.
        let mut channels = 0;
        for _ in 0..64 {
            match place {
                Place::Gone(_) => return place,
                Place::Pool(p) => {
                    let mut ways: Vec<(PoolExit, f64)> = Vec::new();
                    for &l in &self.links_of_pool[p] {
                        if now.link_flow[l] > 0.0 {
                            ways.push((PoolExit::Link(self.topo.link_node[l]), now.link_flow[l]));
                        }
                    }
                    let i = self.topo.nodes + p;
                    if now.export[i] > 0.0 {
                        ways.push((PoolExit::Gone(self.exported(i)), now.export[i]));
                    }
                    if now.withdrawal[i] > 0.0 {
                        ways.push((PoolExit::Gone(Fate::Diverted), now.withdrawal[i]));
                    }
                    if now.back && now.inflow.get(i).copied().unwrap_or(0.0) > 0.0 {
                        ways.push((PoolExit::Gone(Fate::Inflow(i)), now.inflow[i]));
                    }
                    let out: f64 = ways.iter().map(|w| w.1).sum();
                    if out <= 0.0 || left <= 0.0 {
                        return place;
                    }
                    let wait = now.wait_for_exit(p, left, out, self.draws(stream).uniform());
                    if wait >= left {
                        return place;
                    }
                    left -= wait;
                    let (u1, u2) = (self.draws(stream).uniform(), self.draws(stream).uniform());
                    match pick(u1, &ways) {
                        // Leaving by a link: arrive at its junction and carry on from there.
                        Some(PoolExit::Link(node)) => match self.route(now, node, u2) {
                            Some(next) => place = next,
                            None => return place,
                        },
                        Some(PoolExit::Gone(fate)) => return Place::Gone(fate),
                        None => return place,
                    }
                }
                Place::Channel(c, x) => {
                    if left <= 0.0 || channels >= 8 {
                        return place;
                    }
                    channels += 1;
                    let len = self.topo.length[c];
                    let f = (x / len).clamp(0.0, 1.0);
                    let u = now.u_up[c] * (1.0 - f) + now.u_down[c] * f;
                    let nx = parcel::step_along_channel(x, u, k, left, self.draws(stream));
                    if let Some((at, down, id)) = self.cut.get(c).copied().flatten() {
                        let s = at * len;
                        let past = |p: f64| if down { p >= s } else { p <= s };
                        let owned = if down { x <= s } else { x >= s };
                        if owned && past(nx) {
                            // As at a junction, only the flow carries anything across:
                            // a crossing made by the random spreading step alone is
                            // turned back.
                            let outward = if down { u > 0.0 } else { u < 0.0 };
                            if outward && past(x + u * left) {
                                return Place::Gone(Fate::Crossed(id));
                            }
                            let (lo, hi) = self.own_part(c);
                            return Place::Channel(c, reflect_into(2.0 * s - nx, lo, hi));
                        }
                    }
                    if (0.0..=len).contains(&nx) {
                        return Place::Channel(c, nx);
                    }
                    // Only the flow carries anything through a junction. A crossing
                    // made by the random spreading step alone is turned back into
                    // the channel: otherwise a parcel jittering about a junction
                    // would be offered its diversions again and again, far beyond
                    // their share of the flow (seen on real data, 25 Nov 2026).
                    if (0.0..=len).contains(&(x + u * left)) {
                        let back = if nx < 0.0 { -nx } else { 2.0 * len - nx };
                        // A reflection at the physical end can overshoot an internal
                        // cut, especially when this reach owns only a short segment.
                        // Reflect again within that segment rather than placing the
                        // parcel in the other reach's water without a handoff.
                        let reflected = if self.cut.get(c).copied().flatten().is_some() {
                            let (lo, hi) = self.own_part(c);
                            reflect_into(back, lo, hi)
                        } else {
                            back.clamp(0.0, len)
                        };
                        return Place::Channel(c, reflected);
                    }
                    // Reached a junction: the time left is the share of the move beyond it.
                    let (node, over) = if nx < 0.0 {
                        (self.topo.up[c], -nx)
                    } else {
                        (self.topo.down[c], nx - len)
                    };
                    let moved = (nx - x).abs().max(f64::EPSILON);
                    left *= (over / moved).clamp(0.0, 1.0);
                    let u = self.draws(stream).uniform();
                    match self.route(now, node, u) {
                        Some(next) => place = next,
                        // Nothing leaving: wait at the end of the channel.
                        None => return Place::Channel(c, if nx < 0.0 { 0.0 } else { len }),
                    }
                }
            }
        }
        place
    }

    /// Each channel's mean velocity now, m/s, positive downstream (net of the
    /// tides in net-flow mode, as the flow particles move); empty before the first day.
    #[must_use]
    pub fn velocities(&self) -> Vec<f32> {
        let Some(now) = self.particle_conditions(self.time) else {
            return Vec::new();
        };
        #[allow(clippy::cast_possible_truncation)]
        now.u_up
            .iter()
            .zip(&now.u_down)
            .map(|(a, b)| f64::midpoint(*a, *b) as f32)
            .collect()
    }
}

/// Repeated reflection in the owned interval, including steps wider than it.
/// A zero-width owned interval stays at its boundary; a subsequent outward
/// advective move is still handed off by the cut check above.
fn reflect_into(x: f64, lo: f64, hi: f64) -> f64 {
    let width = hi - lo;
    if width <= 0.0 {
        return lo;
    }
    if (lo..=hi).contains(&x) {
        return x;
    }
    let folded = (x - lo).rem_euclid(2.0 * width);
    (lo + if folded <= width {
        folded
    } else {
        2.0 * width - folded
    })
    .clamp(lo, hi)
}

/// How something leaves a pool.
#[derive(Debug, Clone, Copy)]
pub(super) enum PoolExit {
    /// Through a link, to this junction.
    Link(usize),
    Gone(Fate),
}

/// One of the ways, in proportion to their weights, using `u` in [0, 1).
pub(super) fn pick<T: Copy>(u: f64, ways: &[(T, f64)]) -> Option<T> {
    let total: f64 = ways.iter().map(|w| w.1).sum();
    if total <= 0.0 {
        return None;
    }
    let mut r = u * total;
    for (p, w) in ways {
        if r < *w {
            return Some(*p);
        }
        r -= w;
    }
    ways.last().map(|w| w.0)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cut_channel(at: f64, down: bool) -> (NetworkTracer, Now) {
        let topo = Topology {
            up: vec![0],
            down: vec![1],
            length: vec![1000.0],
            nodes: 2,
            sea: vec![],
            pools: 0,
            link_pool: vec![],
            link_node: vec![],
        };
        let mut tracer = NetworkTracer::new(topo, 0.0, 7, 0.0);
        tracer.set_cuts(&[(0, at, down)]);
        let now = Now {
            u_up: vec![0.0],
            u_down: vec![0.0],
            q_up: vec![0.0],
            q_down: vec![0.0],
            volume: vec![1000.0],
            export: vec![0.0; 2],
            withdrawal: vec![0.0; 2],
            pool_volume: vec![],
            pool_motion: Vec::new(),
            link_flow: vec![],
            inflow: vec![0.0; 2],
            back: false,
        };
        (tracer, now)
    }

    #[test]
    fn dispersion_reflections_never_bypass_an_internal_cut() {
        // Both short owned pieces and both orientations, including a narrow
        // internal cut. Diffusion alone must never enter unowned water.
        for (at, down) in [
            (0.0045, true),
            (0.9211, false),
            (0.9211, true),
            (0.0045, false),
        ] {
            let (mut tracer, now) = cut_channel(at, down);
            let (lo, hi) = tracer.own_part(0);
            let mut place = Place::Channel(0, f64::midpoint(lo, hi));
            for _ in 0..10_000 {
                place = tracer.advance(place, 60.0, &now, 100.0);
                assert!(
                    matches!(place, Place::Channel(0, x) if x >= lo && x <= hi),
                    "{at} {down}: {place:?}"
                );
            }
        }
    }

    #[test]
    fn advective_cut_handoffs_work_from_inside_and_at_the_cut() {
        for down in [false, true] {
            let (mut tracer, mut now) = cut_channel(0.5, down);
            let velocity = if down { 1.0 } else { -1.0 };
            now.u_up[0] = velocity;
            now.u_down[0] = velocity;
            for x in [500.0 - velocity, 500.0] {
                assert_eq!(
                    tracer.advance(Place::Channel(0, x), 2.0, &now, 0.0),
                    Place::Gone(Fate::Crossed(0))
                );
            }
            now.u_up[0] = 0.0;
            now.u_down[0] = 0.0;
            assert_eq!(
                tracer.advance(Place::Channel(0, 500.0), 2.0, &now, 0.0),
                Place::Channel(0, 500.0)
            );
        }
    }

    #[test]
    fn mixed_drift_and_dispersion_preserve_advective_handoffs() {
        for down in [false, true] {
            let (mut tracer, mut now) = cut_channel(if down { 0.1 } else { 0.9 }, down);
            let (lo, hi) = tracer.own_part(0);
            let x = f64::midpoint(lo, hi);
            let velocity = if down { 1.0 } else { -1.0 };
            now.u_up[0] = velocity;
            now.u_down[0] = velocity;
            let mut handed = 0;
            let mut retained = 0;
            for seed in 0..100 {
                tracer.rng = Rng::new(seed);
                let mut probe = tracer.rng.clone();
                let proposed = parcel::step_along_channel(x, velocity, 100.0, 60.0, &mut probe);
                let crosses = if down { proposed >= hi } else { proposed <= lo };
                let result = tracer.advance(Place::Channel(0, x), 60.0, &now, 100.0);
                if crosses {
                    assert_eq!(result, Place::Gone(Fate::Crossed(0)));
                    handed += 1;
                } else {
                    assert!(matches!(result, Place::Channel(0, p) if p >= lo && p <= hi));
                    retained += 1;
                }
            }
            assert!(handed > 0 && retained > 0);
        }
    }

    #[test]
    fn reflection_handles_multiple_widths_without_sticking_at_the_cut() {
        assert_eq!(reflect_into(-17.0, 0.0, 4.0), 1.0);
        assert_eq!(reflect_into(23.0, 10.0, 14.0), 13.0);
        assert_eq!(reflect_into(42.0, 4.0, 4.0), 4.0);
    }
}
