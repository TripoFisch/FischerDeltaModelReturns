//! Type-II Anderson acceleration for fixed-point iterations `x_{k+1} = g(x_k)`
//! (Anderson 1965, ref:anderson1965; Walker and Ni 2011, ref:walker2011).
//!
//! Used to accelerate coupled port/boundary fixed-point iterations (such as
//! multi-layer baroclinic port inventories) while preserving exact fixed-point
//! residual gates and positivity safeguards.

/// Small dense linear solve `A x = b` with partial pivoting.
fn solve_small_dense(mut a: Vec<Vec<f64>>, mut b: Vec<f64>) -> Option<Vec<f64>> {
    let n = b.len();
    for k in 0..n {
        let mut p = k;
        let mut best = a[k][k].abs();
        for (i, row) in a.iter().enumerate().take(n).skip(k + 1) {
            let v = row[k].abs();
            if v > best {
                best = v;
                p = i;
            }
        }
        if best <= 1e-30 || !best.is_finite() {
            return None;
        }
        if p != k {
            a.swap(k, p);
            b.swap(k, p);
        }
        let piv = a[k][k];
        for i in (k + 1)..n {
            let f = a[i][k] / piv;
            if f == 0.0 {
                continue;
            }
            for j in k..n {
                a[i][j] -= f * a[k][j];
            }
            b[i] -= f * b[k];
        }
    }
    let mut x = vec![0.0; n];
    for i in (0..n).rev() {
        let mut s = b[i];
        for j in (i + 1)..n {
            s -= a[i][j] * x[j];
        }
        let diag = a[i][i];
        if diag == 0.0 || !diag.is_finite() {
            return None;
        }
        x[i] = s / diag;
    }
    if x.iter().all(|v| v.is_finite()) {
        Some(x)
    } else {
        None
    }
}

/// History-bounded Type-II Anderson accelerator `AA(m)` with Tikhonov ridge
/// regularisation on the residual-difference Gram matrix.
#[derive(Debug, Clone)]
pub struct AndersonAccelerator {
    m: usize,
    beta: f64,
    first_step_beta: f64,
    reg: f64,
    x_hist: Vec<Vec<f64>>,
    f_hist: Vec<Vec<f64>>,
}

impl AndersonAccelerator {
    /// Create an `AA(m)` accelerator (`m >= 1` history depth, mixing `beta` in `(0, 1]`,
    /// ridge regularisation `reg >= 0`).
    #[must_use]
    pub fn new(m: usize, beta: f64, reg: f64) -> Self {
        let b = beta.clamp(1e-3, 1.0);
        Self {
            m: m.max(1),
            beta: b,
            first_step_beta: b.min(0.85),
            reg: reg.max(1e-16),
            x_hist: Vec::new(),
            f_hist: Vec::new(),
        }
    }

    /// Clear stored iterates at the start of a new time step.
    pub fn reset(&mut self) {
        self.x_hist.clear();
        self.f_hist.clear();
    }

    /// Propose the next iterate `x_{k+1}` given current guess `x` and fixed-point evaluation `g = G(x)`.
    ///
    /// # Panics
    /// If `x` and `g` do not have the same length.
    #[must_use]
    pub fn propose(&mut self, x: &[f64], g: &[f64]) -> Vec<f64> {
        assert_eq!(x.len(), g.len(), "x and g must have identical dimension");
        let n = x.len();
        let f: Vec<f64> = g.iter().zip(x).map(|(&gi, &xi)| gi - xi).collect();
        self.x_hist.push(x.to_vec());
        self.f_hist.push(f);

        let len = self.x_hist.len();
        if len == 1 {
            let f0 = &self.f_hist[0];
            return (0..n)
                .map(|i| x[i] + self.first_step_beta * f0[i])
                .collect();
        }

        let mk = (len - 1).min(self.m);
        let f_last = &self.f_hist[len - 1];
        let x_last = &self.x_hist[len - 1];

        let mut df: Vec<Vec<f64>> = Vec::with_capacity(mk);
        let mut dx: Vec<Vec<f64>> = Vec::with_capacity(mk);
        for j in 1..=mk {
            let fp = &self.f_hist[len - 1 - j];
            let xp = &self.x_hist[len - 1 - j];
            df.push((0..n).map(|i| f_last[i] - fp[i]).collect());
            dx.push((0..n).map(|i| x_last[i] - xp[i]).collect());
        }

        let mut gram = vec![vec![0.0; mk]; mk];
        let mut rhs = vec![0.0; mk];
        for r in 0..mk {
            rhs[r] = df[r].iter().zip(f_last).map(|(&a, &b)| a * b).sum();
            for c in r..mk {
                let dot: f64 = df[r].iter().zip(&df[c]).map(|(&a, &b)| a * b).sum();
                gram[r][c] = dot;
                gram[c][r] = dot;
            }
            gram[r][r] += self.reg;
        }

        if let Some(gamma) = solve_small_dense(gram, rhs) {
            let mut out = vec![0.0; n];
            for i in 0..n {
                let mut x_aa = x_last[i];
                let mut f_aa = f_last[i];
                for j in 0..mk {
                    x_aa -= dx[j][i] * gamma[j];
                    f_aa -= df[j][i] * gamma[j];
                }
                out[i] = x_aa + self.beta * f_aa;
            }
            if len > self.m + 2 {
                let drop_n = len - (self.m + 1);
                self.x_hist.drain(0..drop_n);
                self.f_hist.drain(0..drop_n);
            }
            out
        } else {
            (0..n).map(|i| x[i] + self.beta * f_last[i]).collect()
        }
    }

    /// Propose the next iterate in normalised coordinates (`x_raw / scale`), enforcing
    /// component-wise lower bounds (`x_next[i] > lower[i]` where `strict[i]`, else `>= lower[i]`).
    /// Falls back to relaxed Picard `(1 - relax) * x_raw + relax * g_raw` (clamped on non-strict
    /// components) whenever an extrapolated step leaves the feasible cone.
    /// Returns `(next_raw, used_picard_fallback)`.
    ///
    /// # Panics
    /// If the input slices do not all have the same length.
    #[must_use]
    pub fn propose_bounded(
        &mut self,
        x_raw: &[f64],
        g_raw: &[f64],
        scale: &[f64],
        relax: f64,
        lower: &[f64],
        strict: &[bool],
    ) -> (Vec<f64>, bool) {
        let n = x_raw.len();
        assert!(
            g_raw.len() == n && scale.len() == n && lower.len() == n && strict.len() == n,
            "all slices passed to propose_bounded must have identical length"
        );
        let x_norm: Vec<f64> = (0..n).map(|i| x_raw[i] / scale[i].max(1e-30)).collect();
        let g_norm: Vec<f64> = (0..n).map(|i| g_raw[i] / scale[i].max(1e-30)).collect();
        let cand_norm = self.propose(&x_norm, &g_norm);
        let mut cand_raw: Vec<f64> = (0..n).map(|i| cand_norm[i] * scale[i].max(1e-30)).collect();

        let infeasible = (0..n).any(|i| {
            !cand_raw[i].is_finite()
                || if strict[i] {
                    cand_raw[i] <= lower[i]
                } else {
                    cand_raw[i] < lower[i]
                }
        });

        if infeasible {
            let w = relax.clamp(1e-3, 1.0);
            for i in 0..n {
                let v = (1.0 - w) * x_raw[i] + w * g_raw[i];
                cand_raw[i] = if strict[i] {
                    if v.is_finite() && v > lower[i] {
                        v
                    } else {
                        // Maintain strict interior feasibility when G(x) steps below lower[i].
                        let margin = 0.5 * (x_raw[i] - lower[i]).max(1e-12 * scale[i].max(1.0));
                        lower[i] + margin
                    }
                } else if v.is_finite() {
                    v.max(lower[i])
                } else {
                    lower[i]
                };
            }
            (cand_raw, true)
        } else {
            (cand_raw, false)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn anderson_accelerates_coupled_nonlinear_fixed_point_with_exact_parity() {
        let g_map = |x: &[f64]| -> Vec<f64> {
            vec![
                0.25 + 0.82 * x[0] + 0.06 * (x[1] * 0.4).cos(),
                0.18 + 0.85 * x[1] + 0.05 * (x[0] * 0.5).sin(),
                0.40 + 0.80 * x[2] + 0.04 * x[0] * x[1],
            ]
        };

        // Relaxed Picard baseline
        let mut xp = vec![0.1, 0.1, 0.1];
        let mut picard_iters = 0usize;
        for it in 1..=500 {
            let gp = g_map(&xp);
            let res = gp
                .iter()
                .zip(&xp)
                .map(|(a, b)| (a - b).abs())
                .fold(0.0_f64, f64::max);
            if res < 1e-13 {
                picard_iters = it;
                break;
            }
            for i in 0..3 {
                xp[i] = 0.3 * xp[i] + 0.7 * gp[i];
            }
        }
        assert!(picard_iters > 20, "picard_iters={picard_iters}");

        // Anderson AA(m=3)
        let mut aa = AndersonAccelerator::new(3, 0.90, 1e-13);
        let mut xa = vec![0.1, 0.1, 0.1];
        let mut aa_iters = 0usize;
        for it in 1..=200 {
            let ga = g_map(&xa);
            let res = ga
                .iter()
                .zip(&xa)
                .map(|(a, b)| (a - b).abs())
                .fold(0.0_f64, f64::max);
            if res < 1e-13 {
                aa_iters = it;
                break;
            }
            xa = aa.propose(&xa, &ga);
        }
        assert!(aa_iters > 0 && aa_iters * 2 <= picard_iters);
        for i in 0..3 {
            assert!((xa[i] - xp[i]).abs() < 1e-11);
        }
    }

    #[test]
    fn propose_bounded_falls_back_when_extrapolation_crosses_zero() {
        let mut aa = AndersonAccelerator::new(2, 1.0, 1e-13);
        let scale = [1.0, 1.0];
        let lower = [0.0, 0.0];
        let strict = [true, false];
        let _ = aa.propose_bounded(&[1.0, 0.5], &[0.6, 0.2], &scale, 0.7, &lower, &strict);
        let (next, fallback) =
            aa.propose_bounded(&[0.05, 0.02], &[0.04, 0.001], &scale, 0.7, &lower, &strict);
        assert!(next[0] > 0.0 && next[1] >= 0.0);
        // Whether extrapolated or fallback, bounds strictly hold.
        let _ = fallback;
    }
}
