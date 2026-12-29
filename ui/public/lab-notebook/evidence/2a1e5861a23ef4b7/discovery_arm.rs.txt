//! Conditional hydraulic reconstructions of one- and two-section storage. SI units.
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
            // A unilateral branch closes if this step's combined drive is adverse.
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
    panic!(
        "Storage iteration did not converge at z={} [{}, {}], H={:?}",
        z, lo, hi, external
    )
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

// Inject after original pressure-only scalar code using discovery_arm_build.py.
// "common" has both mouths. Single western arm may also have an interior reach.
// All rates SI, positive inbound (internal positive into the blind interior).

#[derive(Clone, Copy)]
struct Conduits {
    pair: [Port; 2],
    inside: Option<Port>,
    west_only: bool,
}

fn scaled(v: &Pond, share: f64) -> Pond {
    assert!((0.0..=1.).contains(&share));
    let mut x = Pond(Vec::new());
    for row in &v.0 {
        x.add(row.z, row.area * share);
    }
    x
}

fn storage(v: &Pond, share: f64, front: f64) -> [Pond; 2] {
    let a = scaled(v, share * front);
    let b = scaled(v, share * (1. - front));
    let c = scaled(v, 1. - share);
    for (i, row) in v.0.iter().enumerate() {
        assert!((a.0[i].v + b.0[i].v + c.0[i].v - row.v).abs() <= 1e-12_f64 * row.v.max(1.));
        assert!(
            (a.0[i].area + b.0[i].area + c.0[i].area - row.area).abs()
                <= 1e-12_f64 * row.area.max(1.)
        );
    }
    [a, b]
}

fn inner(length: f64, scale: f64, k: f64) -> Port {
    assert!(length > 0. && scale > 0. && k >= 0.);
    let a = k / (2. * G * (C * scale).powi(2));
    Port {
        inertia: length / (G * C * scale),
        loss_in: a,
        loss_out: a,
    }
}

fn link(head: f64, old: f64, dt: f64, p: Port) -> (f64, f64) {
    if p.loss_in == 0. {
        let slope = dt / p.inertia;
        return (old + slope * head, slope);
    }
    let (q, d, _) = p.flow(head, old, dt);
    (q, d)
}

fn paired(
    v: &[Pond; 2],
    prior: [Row; 2],
    p: Conduits,
    old: [f64; 3],
    external: [f64; 2],
    dt: f64,
) -> ([Row; 2], [f64; 3], usize) {
    let out = if p.west_only {
        [external[1], external[1]]
    } else {
        external
    };
    let Some(inside) = p.inside else {
        let (r, q, _, _, n) = step(&v[0], prior[0], p.pair, [old[0], old[1]], out, dt);
        return ([r, v[1].level(r.z)], [q[0], q[1], 0.], n);
    };
    assert!(p.west_only && p.pair[1].inertia > 0.);
    let (mut a, mut b) = (prior[0].z, prior[1].z);
    for k in 1..=60 {
        let x = v[0].level(a);
        let y = v[1].level(b);
        let (q, g, _) = p.pair[1].flow(external[1] - a, old[1], dt);
        let (r, f) = link(a - b, old[2], dt, inside);
        let h = x.v - prior[0].v - dt * (q - r);
        let j = y.v - prior[1].v - dt * r;
        if h.abs().max(j.abs()) < 1e-6 {
            return ([x, y], [0., q, r], k);
        }
        // Schur complement of front and rear monotone storage slopes.
        let c = dt * f;
        let t = x.area + dt * g;
        let det = t * y.area + c * (t + y.area);
        assert!(det > 0.);
        a -= (y.area * h + c * (h + j)) / det;
        b -= (t * j + c * (h + j)) / det;
    }
    panic!("Coupled storage nonconvergence at t={} z={:?}", dt, [a, b]);
}

fn run(v: &Pond, h: &[f64], delta: &[Vec<f64>], args: &[f64], out: &mut impl Write) {
    let [rate,idx,offset,delay,factor,west,share,front,le,lw,scale,east_ebb,west_ebb,li,area_i,loss]:[f64;16]=args.try_into().unwrap();
    let secs = rate as usize;
    assert!(secs > 0 && 900 % secs == 0);
    let west_only = west == 1.;
    let pair = [
        if west_only {
            Port {
                inertia: 0.,
                loss_in: 0.,
                loss_out: 0.,
            }
        } else {
            Port::new(le, scale, east_ebb)
        },
        Port::new(lw, scale, west_ebb),
    ];
    let inside = (front < 1.).then(|| inner(li, area_i, loss));
    assert!(front > 0. && front <= 1. && share > 0. && share <= 1.);
    let pond = storage(v, share, front);
    let c = Conduits {
        pair,
        inside,
        west_only,
    };
    let init_z = h[0] + offset;
    let start = [pond[0].level(init_z), pond[1].level(init_z)];
    let mut water = start;
    let mut q = [0.; 3];
    let mut gross = [0f64; 3];
    let mut input = [0f64; 3];
    let (mut work, mut loss, mut net, mut pressure, mut kinetic) = (0., 0., 0., 0., 0.);
    let (mut low, mut peak, mut peak_eq, mut worst_mass) = (start[0].v, 0f64, 0f64, 0f64);
    let (mut worst, mut count, mut closing, mut coast) = (0usize, 0usize, 0usize, 0usize);
    push(out, &[h[0], h[0], 0., 0., 0.]);
    let f = &delta[idx as usize];
    let total = (h.len() - 1) * 900;
    for i in 1..=total / secs {
        let time = (i * secs) as f64;
        let src = [
            force(h, time) + offset,
            force(h, time - delay) + offset + factor * force(f, time),
        ];
        let (wet, r, n) = paired(&pond, water, c, q, src, rate);
        worst = worst.max(n);
        count += n;
        let heads = [src[0] - wet[0].z, src[1] - wet[0].z, wet[0].z - wet[1].z];
        for k in 0..3 {
            let pipe = match k {
                0 if west_only => {
                    assert_eq!(r[0], 0.);
                    continue;
                }
                2 => match inside {
                    Some(p) => p,
                    None => {
                        assert_eq!(r[2], 0.);
                        continue;
                    }
                },
                _ => pair[k],
            };
            let d = r[k] - q[k];
            let alpha = if r[k] < 0. {
                pipe.loss_out
            } else {
                pipe.loss_in
            };
            let drop = alpha * r[k] * r[k].abs();
            let diff = pipe.inertia * d / rate + drop - heads[k];
            let unilateral = k == 0 && east_ebb == 0.;
            if unilateral {
                assert!(r[k] >= 0.);
                if r[k] == 0. && q[k] > 0. {
                    closing += 1;
                }
                if heads[k] < 0. && r[k] > 0. {
                    coast += 1;
                }
            }
            let err = if unilateral && r[k] == 0. {
                diff.min(0.).abs()
            } else {
                diff.abs()
            };
            peak_eq = peak_eq.max(err);
            let dq = rate * r[k];
            let cost = drop * dq;
            assert!(cost >= 0.);
            loss += cost;
            if k < 2 {
                work += src[k] * dq;
                net += dq;
            }
            kinetic += 0.5 * pipe.inertia * d * d;
            input[k] += dq;
            gross[k] += dq.abs();
            peak = peak.max(r[k].abs());
        }
        for k in 0..2 {
            let dv = wet[k].v - water[k].v;
            let volume = if k == 0 {
                rate * (r[0] + r[1] - r[2])
            } else {
                rate * r[2]
            };
            worst_mass = worst_mass.max((dv - volume).abs());
            pressure += wet[k].z * dv - (wet[k].potential - water[k].potential);
            if k == 0 || inside.is_some() {
                low = low.min(wet[k].v);
            }
        }
        water = wet;
        q = r;
        if i * secs % 900 == 0 {
            push(
                out,
                &[wet[0].z - offset, wet[1].z - offset, r[0], r[1], r[2]],
            );
        }
    }
    let energy = water[0].potential - start[0].potential + water[1].potential - start[1].potential
        + 0.5
            * (pair[0].inertia * q[0] * q[0]
                + pair[1].inertia * q[1] * q[1]
                + inside.map_or(0., |i| i.inertia * q[2] * q[2]));
    let dv1 = water[0].v - start[0].v;
    let dv2 = water[1].v - start[1].v;
    let all = (dv1 + dv2 - net).abs() / (gross[0] + gross[1]).max(1.);
    let one = (dv1 - input[0] - input[1] + input[2]).abs() / (gross.iter().sum::<f64>()).max(1.);
    let two = (dv2 - input[2]).abs() / gross[2].max(1.);
    let drift = (work - energy - loss - pressure - kinetic).abs()
        / (work.abs() + energy.abs() + loss).max(1.);
    push(
        out,
        &[
            gross[0],
            gross[1],
            gross[2],
            input[0],
            input[1],
            input[2],
            work,
            energy,
            loss,
            pressure,
            kinetic,
            drift,
            all,
            one,
            two,
            peak_eq,
            low,
            peak,
            worst_mass,
            worst as f64,
            count as f64,
            closing as f64,
            coast as f64,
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
    let rows = next(&mut data) as usize;
    let gradients: Vec<Vec<f64>> = (0..rows)
        .map(|_| (0..points).map(|_| next(&mut data)).collect())
        .collect();
    let trials = next(&mut data) as usize;
    let mut output = std::io::BufWriter::new(std::io::stdout());
    for _ in 0..trials {
        let args: Vec<f64> = (0..16).map(|_| next(&mut data)).collect();
        run(&pond, &source, &gradients, &args, &mut output);
    }
    assert!(data.next().is_none());
}

#[cfg(test)]
mod tests {
    use super::*;
    fn pond() -> Pond {
        let mut p = Pond(Vec::new());
        p.add(-2., 1e6);
        p.add(6., 1e6);
        p
    }
    fn plain() -> Conduits {
        Conduits {
            pair: [
                Port {
                    inertia: 0.,
                    loss_in: 0.,
                    loss_out: 0.,
                },
                Port::new(850., 1., 1.),
            ],
            inside: Some(inner(1500., 1., 1.)),
            west_only: true,
        }
    }

    #[test]
    fn unilateral() {
        for l in [0., 170., 1700.] {
            let p = Port::new(l, 1., 0.);
            let mut q = 0.;
            let mut stops = 0;
            let mut adverse = 0;
            for i in 0..145 {
                let h = 0.08 * ((i as f64) * std::f64::consts::PI / 12.).sin();
                let (r, _, diss) = p.flow(h, q, 30.);
                let res = p.inertia * (r - q) / 30. + p.loss_in * r * r - h;
                assert!(r >= 0. && res >= -1e-10 && (r * res).abs() < 1e-9 && diss >= 0.);
                if r == 0. && q > 0. {
                    stops += 1;
                }
                if r > 0. && h < 0. {
                    adverse += 1;
                }
                q = r;
            }
            assert!(stops >= 5);
            if l > 0. {
                assert!(adverse > 0);
            }
        }
    }

    #[test]
    fn still() {
        let p = storage(&pond(), 0.65, 0.372);
        let start = [p[0].level(1.), p[1].level(1.)];
        let (z, q, _) = paired(&p, start, plain(), [0.; 3], [-1., 1.], 30.);
        assert_eq!(q, [0.; 3]);
        assert_eq!(z[0].z, 1.);
        assert_eq!(z[1].z, 1.);
    }

    #[test]
    fn free_oscillator() {
        // Closed source, two identical basins, lossless inner conduit.
        // The amplitude decays exactly as the implicit Euler rotation.
        let p = storage(&pond(), 1., 0.5);
        let mut c = plain();
        c.inside = Some(inner(1500., 1., 0.));
        let mut z = [p[0].level(1.05), p[1].level(0.95)];
        let mut q = [0.; 3];
        let dt = 30.;
        let omega = (2. / (z[0].area * c.inside.unwrap().inertia)).sqrt();
        let angle = (dt * omega).atan();
        let radius = 1. / (dt * omega).hypot(1.);
        for k in 1..=150 {
            // Set the imposed level exactly equal to the known next front value.
            let h = 1. + 0.05 * radius.powi(k) * (angle * k as f64).cos();
            let (next, flux, _) = paired(&p, z, c, q, [h, h], dt);
            assert!((next[0].z - h).abs() < 1e-10);
            assert!((next[1].z - (2. - h)).abs() < 1e-10);
            assert!(flux[1].abs() < 1e-8);
            q = flux;
            z = next;
        }
    }

    #[test]
    fn collapse() {
        let p = pond();
        let a = storage(&p, 0.53, 0.5);
        let b = storage(&p, 0.53, 1.);
        let mut u = [a[0].level(1.), a[1].level(1.)];
        let mut v = [b[0].level(1.), b[1].level(1.)];
        let (mut x, mut y) = ([0.; 3], [0.; 3]);
        let mut left = plain();
        left.inside = Some(inner(5e-4, 1., 0.));
        let mut right = left;
        right.inside = None;
        for k in 1..=200 {
            let h = 1. + 0.05 * (k as f64 / 37.).sin();
            let (s, q, _) = paired(&a, u, left, x, [0., h], 30.);
            let (t, r, _) = paired(&b, v, right, y, [0., h], 30.);
            assert!((s[0].z - t[0].z).abs() < 2e-6 && (s[1].z - t[0].z).abs() < 2e-6);
            u = s;
            x = q;
            v = t;
            y = r;
        }
    }

    #[test]
    fn reversal_and_energy() {
        let p = storage(&pond(), 0.65, 0.372);
        let mut z = [p[0].level(1.), p[1].level(1.)];
        let mut q = [0.; 3];
        let mut a = 0.;
        let mut b = 0.;
        let mut balance = 0.;
        let c = plain();
        for j in 1..=500 {
            let h = 1. + 0.3 * (j as f64 / 40.).sin();
            let (x, r, _) = paired(&p, z, c, q, [0., h], 30.);
            let work = 30. * r[1] * h;
            let mut change = x[0].potential + x[1].potential - z[0].potential - z[1].potential;
            for k in 1..=2 {
                let p = if k == 1 { c.pair[1] } else { c.inside.unwrap() };
                change += 0.5 * p.inertia * (r[k] * r[k] - q[k] * q[k])
                    + 30. * p.loss_in * r[k].abs().powi(3);
            }
            assert!(work - change > -0.00001);
            if r[2] > 0. {
                a += r[2]
            } else {
                b += r[2]
            }
            balance += 30. * r[1];
            q = r;
            z = x;
        }
        assert!(a > 0. && b < 0.);
        let volume = z[0].v + z[1].v - p[0].level(1.).v - p[1].level(1.).v;
        assert!((balance - volume).abs() < 0.001);
    }
}
