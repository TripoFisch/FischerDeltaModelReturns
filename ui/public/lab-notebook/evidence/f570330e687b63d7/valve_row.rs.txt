/// Normalize by a one-metre driving head. Only the derivative uses the
/// near-zero floor. The two inequalities enforce the original exact law.
fn valve_row(q: f64, dh: f64, s: f64, coef: f64, method: &str) -> (f64, f64, f64) {
    let q0 = (2.0 * G).sqrt() * coef;
    let a = s * q / q0;
    let b = a * a.abs() - s * dh;
    let (f, fa, fb) = match method {
        "norm" => {
            let r = a.hypot(b);
            if r == 0.0 {
                (0.0, 1.0, 0.0)
            } else {
                let f = if a + b > 0.0 {
                    2.0 * a * b / (a + b + r)
                } else {
                    a + b - r
                };
                (f, 1.0 - a / r, 1.0 - b / r)
            }
        }
        "minimum" | "head" => {
            let shut = if method == "head" {
                s * dh <= 0.0
            } else {
                a <= b
            };
            if shut {
                (a, 1.0, 0.0)
            } else {
                (b, 0.0, 1.0)
            }
        }
        _ => panic!("unknown method"),
    };
    let dq = s * (fa + fb * 2.0 * q.abs().max(OPENING_Q_FLOOR) / q0) / q0;
    (f, dq, s * fb)
}

#[cfg(test)]
mod valve_tests {
    use super::*;
    #[test]
    fn valve_sign_roots_and_gradient() {
        let coef = 104.51592;
        for name in ["head", "norm", "minimum"] {
            for s in [-1.0, 1.0] {
                let law = |q, h| valve_row(q, h, s, coef, name);
                for h in [-2.0_f64, -0.1, 0.0, 1e-10, 0.01, 3.0] {
                    let q = s * coef * (2.0 * G * h.max(0.0)).sqrt();
                    assert!(law(q, h * s).0.abs() < 1e-12);
                    assert!(law(-s, h * s).0 < 0.0);
                }
                for q in [-17.0, 1.5, 65.0] {
                    for h in [-0.007, 0.2] {
                        let (_, dq, dz) = law(q, h);
                        let eps = 1e-6;
                        let u = (law(q + eps, h).0 - law(q - eps, h).0) / (2.0 * eps);
                        let v = (law(q, h - eps).0 - law(q, h + eps).0) / (2.0 * eps);
                        assert!((dq - u).abs() < 1e-8 && (dz - v).abs() < 1e-8);
                    }
                }
            }
        }
    }
}
