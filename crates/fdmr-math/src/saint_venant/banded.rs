//! A banded linear system solved by Gaussian elimination with partial
//! pivoting, and the reverse Cuthill-McKee ordering that keeps a sparse,
//! structurally symmetric system's band narrow (Cuthill and McKee 1969,
//! ref:cuthill1969). Row interchanges widen the upper band by the lower
//! band's width, so a row stores `kl` extra places for them.

// Authors' names in the documentation (McKee) are not code.
#![allow(clippy::doc_markdown)]

/// A system's matrix singular at a pivot: no unique solution.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Singular(pub usize);

/// An `n` x `n` banded matrix with `kl` places below the diagonal and `ku` above.
#[derive(Debug, Clone)]
pub(crate) struct Banded {
    n: usize,
    kl: usize,
    ku: usize,
    ld: usize,
    a: Vec<f64>,
}

impl Banded {
    pub(crate) fn new(n: usize, kl: usize, ku: usize) -> Self {
        let ld = 2 * kl + ku + 1;
        Self {
            n,
            kl,
            ku,
            ld,
            a: vec![0.0; n * ld],
        }
    }

    fn at(&self, i: usize, j: usize) -> usize {
        debug_assert!(
            j + self.kl >= i && j <= i + self.kl + self.ku,
            "({i}, {j}) outside the band"
        );
        i * self.ld + (j + self.kl - i)
    }

    /// Add `v` at row `i`, column `j`, which must lie in the band.
    pub(crate) fn add(&mut self, i: usize, j: usize, v: f64) {
        assert!(
            j + self.kl >= i && j <= i + self.ku,
            "({i}, {j}) outside the band"
        );
        let k = self.at(i, j);
        self.a[k] += v;
    }

    /// Zero all entries in place without reallocating.
    pub(crate) fn clear(&mut self) {
        self.a.fill(0.0);
    }

    /// Solve `A X = B` in place with zero heap allocations, where `rhs` holds
    /// `n * nrhs` values interleaved by row: `rhs[row * nrhs + col]`.
    pub(crate) fn solve_interleaved(
        &mut self,
        rhs: &mut [f64],
        nrhs: usize,
    ) -> Result<(), Singular> {
        let (n, kl, ku) = (self.n, self.kl, self.ku);
        debug_assert_eq!(rhs.len(), n * nrhs);
        for k in 0..n {
            let last = (k + kl).min(n - 1);
            let mut p = k;
            let mut best = self.a[self.at(k, k)].abs();
            for i in k + 1..=last {
                let v = self.a[self.at(i, k)].abs();
                if v > best {
                    best = v;
                    p = i;
                }
            }
            if best == 0.0 || !best.is_finite() {
                return Err(Singular(k));
            }
            let right = (k + kl + ku).min(n - 1);
            if p != k {
                for j in k..=right {
                    let (x, y) = (self.at(k, j), self.at(p, j));
                    self.a.swap(x, y);
                }
                for c in 0..nrhs {
                    rhs.swap(k * nrhs + c, p * nrhs + c);
                }
            }
            let pivot = self.a[self.at(k, k)];
            for i in k + 1..=last {
                let f = self.a[self.at(i, k)] / pivot;
                if f == 0.0 {
                    continue;
                }
                for j in k..=right {
                    let v = self.a[self.at(k, j)];
                    let x = self.at(i, j);
                    self.a[x] -= f * v;
                }
                for c in 0..nrhs {
                    let rk = rhs[k * nrhs + c];
                    rhs[i * nrhs + c] -= f * rk;
                }
            }
        }
        for i in (0..n).rev() {
            let right = (i + kl + ku).min(n - 1);
            let diag = self.a[self.at(i, i)];
            for c in 0..nrhs {
                let mut s = rhs[i * nrhs + c];
                for j in i + 1..=right {
                    s -= self.a[self.at(i, j)] * rhs[j * nrhs + c];
                }
                rhs[i * nrhs + c] = s / diag;
            }
        }
        Ok(())
    }

    /// Solve A x = b for each right-hand side in place, destroying A.
    pub(crate) fn solve(mut self, rhs: &mut [Vec<f64>]) -> Result<(), Singular> {
        let (n, kl, ku) = (self.n, self.kl, self.ku);
        for k in 0..n {
            let last = (k + kl).min(n - 1);
            let mut p = k;
            let mut best = self.a[self.at(k, k)].abs();
            for i in k + 1..=last {
                let v = self.a[self.at(i, k)].abs();
                if v > best {
                    best = v;
                    p = i;
                }
            }
            if best == 0.0 || !best.is_finite() {
                return Err(Singular(k));
            }
            let right = (k + kl + ku).min(n - 1);
            if p != k {
                for j in k..=right {
                    let (x, y) = (self.at(k, j), self.at(p, j));
                    self.a.swap(x, y);
                }
                for b in rhs.iter_mut() {
                    b.swap(k, p);
                }
            }
            let pivot = self.a[self.at(k, k)];
            for i in k + 1..=last {
                let f = self.a[self.at(i, k)] / pivot;
                if f == 0.0 {
                    continue;
                }
                for j in k..=right {
                    let v = self.a[self.at(k, j)];
                    let x = self.at(i, j);
                    self.a[x] -= f * v;
                }
                for b in rhs.iter_mut() {
                    b[i] -= f * b[k];
                }
            }
        }
        for b in rhs.iter_mut() {
            for i in (0..n).rev() {
                let right = (i + kl + ku).min(n - 1);
                let mut s = b[i];
                for j in i + 1..=right {
                    s -= self.a[self.at(i, j)] * b[j];
                }
                b[i] = s / self.a[self.at(i, i)];
            }
        }
        Ok(())
    }
}

/// The reverse Cuthill-McKee order of a graph given by its neighbour lists:
/// `order[new] = old`. Each connected part starts from a vertex of least
/// degree, and neighbours are visited by rising degree.
pub(crate) fn rcm(adj: &[Vec<usize>]) -> Vec<usize> {
    let n = adj.len();
    let mut seen = vec![false; n];
    let mut order = Vec::with_capacity(n);
    let mut by_degree: Vec<usize> = (0..n).collect();
    by_degree.sort_by_key(|&v| adj[v].len());
    for &start in &by_degree {
        if seen[start] {
            continue;
        }
        seen[start] = true;
        let first = order.len();
        order.push(start);
        let mut head = first;
        while head < order.len() {
            let v = order[head];
            head += 1;
            let mut next: Vec<usize> = adj[v].iter().copied().filter(|&w| !seen[w]).collect();
            next.sort_by_key(|&w| adj[w].len());
            next.dedup();
            for w in next {
                if !seen[w] {
                    seen[w] = true;
                    order.push(w);
                }
            }
        }
    }
    order.reverse();
    order
}

/// The half bandwidth of a graph under an order (`pos[old] = new`).
pub(crate) fn bandwidth(adj: &[Vec<usize>], pos: &[usize]) -> usize {
    adj.iter()
        .enumerate()
        .flat_map(|(v, ws)| ws.iter().map(move |&w| pos[v].abs_diff(pos[w])))
        .max()
        .unwrap_or(0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[allow(clippy::needless_range_loop)]
    fn a_banded_solve_matches_the_dense_answer_with_pivoting() {
        // A tridiagonal-plus system whose first pivot is zero: pivoting needed.
        let n = 6;
        let mut m = Banded::new(n, 1, 1);
        let mut dense = vec![vec![0.0; n]; n];
        for i in 0..n {
            for j in i.saturating_sub(1)..=(i + 1).min(n - 1) {
                let v = if i == j && i == 0 {
                    0.0
                } else {
                    1.0 + (i * 7 + j * 3) as f64 % 5.0
                };
                m.add(i, j, v);
                dense[i][j] = v;
            }
        }
        let x: Vec<f64> = (0..n).map(|i| i as f64 - 2.5).collect();
        let b: Vec<f64> = (0..n)
            .map(|i| (0..n).map(|j| dense[i][j] * x[j]).sum())
            .collect();
        let mut rhs = vec![b];
        m.solve(&mut rhs).unwrap();
        for i in 0..n {
            assert!(
                (rhs[0][i] - x[i]).abs() < 1e-9,
                "{i}: {} vs {}",
                rhs[0][i],
                x[i]
            );
        }
    }

    #[test]
    fn rcm_narrows_a_scrambled_chain() {
        // A chain 0-1-2-...-9 numbered out of order has a wide band; RCM restores it.
        let label = [7, 2, 9, 0, 5, 3, 8, 1, 6, 4];
        let mut adj = vec![Vec::new(); 10];
        for k in 0..9 {
            let (a, b) = (label[k], label[k + 1]);
            adj[a].push(b);
            adj[b].push(a);
        }
        let ident: Vec<usize> = (0..10).collect();
        assert!(bandwidth(&adj, &ident) > 1);
        let order = rcm(&adj);
        let mut pos = vec![0; 10];
        for (new, &old) in order.iter().enumerate() {
            pos[old] = new;
        }
        assert_eq!(bandwidth(&adj, &pos), 1);
    }

    #[test]
    fn solve_interleaved_matches_solve_with_pivoting() {
        let n = 5;
        let mut m1 = Banded::new(n, 2, 2);
        let mut m2 = Banded::new(n, 2, 2);
        for i in 0..n {
            for j in i.saturating_sub(2)..=(i + 2).min(n - 1) {
                let v = if i == 0 && j == 0 {
                    0.0
                } else {
                    1.5 + ((i * 5 + j * 3) % 7) as f64
                };
                m1.add(i, j, v);
                m2.add(i, j, v);
            }
        }
        let b0 = vec![1.0, -2.0, 3.5, 0.5, -1.5];
        let b1 = vec![-0.5, 4.0, -1.0, 2.5, 3.0];
        let b2 = vec![2.0, 1.0, 0.0, -3.0, 1.25];
        let mut interleaved = vec![0.0; n * 3];
        for r in 0..n {
            interleaved[r * 3] = b0[r];
            interleaved[r * 3 + 1] = b1[r];
            interleaved[r * 3 + 2] = b2[r];
        }
        let mut vecs = vec![b0, b1, b2];
        m1.solve(&mut vecs).unwrap();
        m2.solve_interleaved(&mut interleaved, 3).unwrap();
        for r in 0..n {
            for c in 0..3 {
                assert_eq!(vecs[c][r].to_bits(), interleaved[r * 3 + c].to_bits());
            }
        }
    }
}
