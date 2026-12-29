//! Diagnostic single-basin storage and momentum equations. SI units throughout.
//! No observation from the interior enters this program.
use std::io::{Read, Write};
use std::str::SplitWhitespace;

const G: f64 = 9.81;
const C: f64 = 1125. * 0.3048 * 0.3048;
const QTR: f64 = 900.;

fn next(s: &mut SplitWhitespace) -> f64 {
    s.next().unwrap().parse::<f64>().unwrap()
}

#[derive(Clone, Copy)]
struct Row {
    z: f64,
    area: f64,
    v: f64,
    potential: f64,
}
impl Row {
    fn advance(&self, z: f64, slope: f64) -> Row {
        let h = z - self.z;
        let dv = self.area * h + 0.5 * slope * h * h;
        // Potential energy relative to the table zero, divided by rho g.
        let gain = self.z * dv + 0.5 * self.area * h * h + slope * h * h * h / 3.;
        Row {
            z,
            area: self.area + slope * h,
            v: self.v + dv,
            potential: self.potential + gain,
        }
    }
}

struct Pond(Vec<Row>);
impl Pond {
    fn add(&mut self, z: f64, area: f64) {
        assert!(area >= 0.);
        let mut row = Row {
            z,
            area,
            v: 0.,
            potential: 0.,
        };
        if let Some(r) = self.0.last() {
            assert!(r.z < z);
            row = r.advance(z, (area - r.area) / (z - r.z));
        }
        row.area = area;
        self.0.push(row);
    }
    fn level(&self, z: f64) -> Row {
        let j = self.0.partition_point(|r| r.z < z).max(1);
        assert!(j < self.0.len() && z >= self.0[0].z);
        let (a, b) = (self.0[j - 1], self.0[j]);
        a.advance(z, (b.area - a.area) / (b.z - a.z))
    }
}

#[derive(Clone, Copy)]
struct Port {
    inertia: f64,
    loss_in: f64,
    loss_out: f64,
}
impl Port {
    fn new(l: f64, scale: f64, out: f64) -> Port {
        assert!(l >= 0. && scale > 0. && out >= 0.);
        let a = 1. / (2. * G * C * C);
        Port {
            inertia: l / (G * scale * C),
            loss_in: a,
            loss_out: if out > 0. { a / (out * out) } else { 0. },
        }
    }
    /// Stable root at either sign. Return conductance and loss rate too.
    fn flow(self, dh: f64, q0: f64, dt: f64) -> (f64, f64, f64) {
        let b = self.inertia / dt;
        let drive = dh + b * q0;
        let a = if drive >= 0. {
            self.loss_in
        } else {
            self.loss_out
        };
        if a == 0. {
            assert!(b == 0.);
            return (0., 0., 0.);
        }
        let disc = (b * b + 4. * a * drive.abs()).sqrt();
        if disc == 0. {
            return (0., 0., 0.);
        }
        let q = 2. * drive / (b + disc);
        let loss = a * q.abs() * q * q;
        assert!(loss.is_finite() && loss >= 0.);
        (q, 1. / disc, loss)
    }
}

fn step(
    pond: &Pond,
    prior: Row,
    ports: [Port; 2],
    old: [f64; 2],
    external: [f64; 2],
    dt: f64,
) -> (Row, [f64; 2], f64, f64, usize) {
    // Solve in head relative to the nearer inlet, so the small difference
    // at a static flow reversal is representable in floating point. In an
    // absolute-stage solve the last two floats can straddle the true root
    // even though both give storage errors larger than the tolerance.
    let j = usize::from((external[1] - prior.z).abs() < (external[0] - prior.z).abs());
    let origin = external[j];
    let mut lo = pond.0[0].z - origin;
    let mut hi = pond.0.last().unwrap().z - origin;
    let mut z = prior.z - origin;
    for it in 1..=128 {
        let now = pond.level(origin + z);
        let (a, u, l) = ports[0].flow((external[0] - origin) - z, old[0], dt);
        let (b, v, r) = ports[1].flow((external[1] - origin) - z, old[1], dt);
        let residual = now.v - prior.v - dt * (a + b);
        if residual.abs() < 1.0e-6 {
            return (now, [a, b], residual, dt * (l + r), it);
        }
        if residual < 0. {
            lo = z;
        } else {
            hi = z;
        }
        let trial = z - residual / (now.area + dt * (u + v));
        // Static openings have an unbounded derivative at zero head.
        // Enforce geometric bracket contraction after 12 Newton attempts.
        z = if it <= 12 && trial > lo && trial < hi {
            trial
        } else {
            0.5 * (lo + hi)
        };
    }
    panic!("Storage iteration did not converge at z={} [{}, {}], H={:?}", z,lo,hi,external)
}

fn force(series: &[f64], t: f64) -> f64 {
    let x = (t / QTR).clamp(0., (series.len() - 1) as f64);
    let i = (x.floor() as usize).min(series.len() - 2);
    series[i] + (series[i + 1] - series[i]) * (x - i as f64)
}

fn push(out: &mut impl Write, values: &[f64]) {
    for x in values {
        assert!(x.is_finite());
        out.write_all(&x.to_le_bytes()).unwrap();
    }
}

fn run(pond: &Pond, h: &[f64], args: &[f64], out: &mut impl Write) {
    let [rate, shift, offset, l1, l2, area, ebb1, ebb2]: [f64; 8] = args.try_into().unwrap();
    let secs = rate as usize;
    assert!(secs > 0 && 900 % secs == 0);
    let ports = [Port::new(l1, area, ebb1), Port::new(l2, area, ebb2)];
    let mut water = pond.level(h[0] + offset);
    let mut q = [0., 0.];
    let init = water;
    let (mut gross, mut input, mut diss, mut work) = (0., 0., 0., 0.);
    let mut max_err: f64 = 0.;
    let mut worst = 0;
    let mut total = 0;
    let (mut positive, mut negative) = ([0., 0.], [0., 0.]);
    let mut low = water.v;
    let mut peak = 0.0_f64;
    push(out, &[water.z - offset, 0., 0.]);
    for i in 1..h.len() {
        for j in 1..=900 / secs {
            let tick = ((i - 1) * 900 + j * secs) as f64;
            let source = [force(h, tick) + offset, force(h, tick - shift) + offset];
            let (new, flow, r, loss, it) = step(pond, water, ports, q, source, rate);
            max_err = max_err.max(r.abs());
            worst = worst.max(it);
            total += it;
            for k in 0..2 {
                input += flow[k] * rate;
                gross += flow[k].abs() * rate;
                work += source[k] * rate * flow[k];
                positive[k] += flow[k].max(0.) * rate;
                negative[k] += (-flow[k]).max(0.) * rate;
                peak = peak.max(flow[k].abs());
            }
            diss += loss;
            low = low.min(new.v);
            assert!(new.v >= 0.);
            water = new;
            q = flow;
        }
        push(out, &[water.z - offset, q[0], q[1]]);
    }
    let mut energy = water.potential - init.potential;
    for k in 0..2 {
        energy += 0.5 * ports[k].inertia * q[k] * q[k];
    }
    push(
        out,
        &[
            gross,
            input,
            diss,
            work,
            energy,
            work - energy - diss,
            (water.v - init.v - input).abs() / gross.max(1.),
            max_err,
            worst as f64,
            total as f64,
            positive[0],
            negative[0],
            positive[1],
            negative[1],
            low,
            peak,
        ],
    );
}

fn main() {
    let mut text = String::new();
    std::io::stdin().read_to_string(&mut text).unwrap();
    let mut data = text.split_whitespace();
    let mut pond = Pond(Vec::new());
    let n = next(&mut data) as usize;
    for _ in 0..n {
        pond.add(next(&mut data), next(&mut data));
    }
    let points = next(&mut data) as usize;
    let source: Vec<f64> = (0..points).map(|_| next(&mut data)).collect();
    let trials = next(&mut data) as usize;
    let mut output = std::io::BufWriter::new(std::io::stdout());
    for _ in 0..trials {
        let params: Vec<f64> = (0..8).map(|_| next(&mut data)).collect();
        run(&pond, &source, &params, &mut output);
    }
    assert!(data.next().is_none());
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn exact_storage() {
        let mut x = Pond(Vec::new());
        x.add(-1., 0.);
        x.add(0., 2.);
        x.add(1., 2.);
        let h = x.level(0.5);
        assert!((h.v - 2.).abs() < 1e-12);
        assert!((h.potential + 1. / 3. - 0.25).abs() < 1e-12);
    }
    #[test]
    fn signed_roots() {
        for len in [0., 500., 1400.] {
            for ebb in [0.5, 1.] {
                let port = Port::new(len, 1., ebb);
                for dh in [-2., -0.2, 0., 0.03, 0.1, 1.] {
                    for q0 in [-45., 0., 60.] {
                        let (q, _, loss) = port.flow(dh, q0, 30.);
                        let a = if q >= 0. { port.loss_in } else { port.loss_out };
                        assert!(
                            (port.inertia * (q - q0) / 30. + a * q * q.abs() - dh).abs() < 1e-11
                        );
                        assert!(loss >= 0.);
                    }
                }
            }
        }
        assert_eq!(Port::new(0., 1., 0.).flow(-0.1, 0., 15.).0, 0.);
    }
    #[test]
    fn still_and_symmetric() {
        let mut pond = Pond(Vec::new());
        pond.add(-1., 1e6);
        pond.add(3., 1e6);
        let prior = pond.level(1.);
        let pair = [Port::new(700., 1., 1.); 2];
        for dh in [0., 0.05, -0.2] {
            let (wet, q, _, _, _) = step(&pond, prior, pair, [0., 0.], [1. + dh, 1. - dh], 60.);
            assert!((wet.z - 1.).abs() < 1e-12 && (q[0] + q[1]).abs() < 1e-10);
        }
    }
}
