//! Collision guard for ambient pool particles only. A proximity test against
//! sparse water samples bounds a pool but cannot see an island between them.
//! Test the whole random-walk segment against mapped outer and inner banks.

use std::sync::Arc;

type Point = (f64, f64);
const SIDE: usize = 256;

#[derive(Clone)]
pub struct PoolBanks(Arc<Boundary>);

struct Boundary {
    west: f64,
    south: f64,
    xscale: f64,
    yscale: f64,
    edges: Vec<[f64; 4]>,
    cells: Vec<Vec<usize>>,
}

impl Boundary {
    fn cell(&self, x: f64, y: f64) -> (usize, usize) {
        (
            (((x - self.west) * self.xscale) as usize).min(SIDE - 1),
            (((y - self.south) * self.yscale) as usize).min(SIDE - 1),
        )
    }

    fn cells_for(&self, a: Point, b: Point) -> impl Iterator<Item = usize> {
        let (i, j) = self.cell(a.0, a.1);
        let (k, l) = self.cell(b.0, b.1);
        (j.min(l)..=j.max(l)).flat_map(move |y| (i.min(k)..=i.max(k)).map(move |x| y * SIDE + x))
    }
}

/// Touching a boundary also rejects a proposal. Very short steps cannot skip
/// narrow islands just because both ends are inside the same sample cloud.
fn touches(a: Point, b: Point, [x, y, u, v]: [f64; 4]) -> bool {
    if a.0.max(b.0) < x.min(u)
        || a.1.max(b.1) < y.min(v)
        || a.0.min(b.0) > x.max(u)
        || a.1.min(b.1) > y.max(v)
    {
        return false;
    }
    let side = |p: Point, q: Point, r: Point| (q.0 - p.0) * (r.1 - p.1) - (q.1 - p.1) * (r.0 - p.0);
    let (c, d) = ((x, y), (u, v));
    side(a, b, c) * side(a, b, d) <= 0.0 && side(c, d, a) * side(c, d, b) <= 0.0
}

impl PoolBanks {
    /// Build once for all pools in the network. Clones share the immutable
    /// index across seeks. Input segments are lon, lat, lon, lat in degrees.
    #[must_use]
    pub fn new(edges: &[[f64; 4]]) -> Option<Self> {
        let [mut w, mut s, mut e, mut n] = [180., 90., -180., -90.];
        for &[x, y, u, v] in edges {
            if ![x, y, u, v].iter().all(|z| z.is_finite()) {
                return None;
            }
            w = x.min(u).min(w);
            s = y.min(v).min(s);
            e = x.max(u).max(e);
            n = y.max(v).max(n);
        }
        if w >= e || s >= n {
            return None;
        }
        let mut grid = Boundary {
            west: w,
            south: s,
            xscale: SIDE as f64 / (e - w),
            yscale: SIDE as f64 / (n - s),
            edges: edges.to_vec(),
            cells: vec![Vec::new(); SIDE * SIDE],
        };
        for (i, &[x, y, u, v]) in edges.iter().enumerate() {
            for cell in grid.cells_for((x, y), (u, v)) {
                grid.cells[cell].push(i);
            }
        }
        Some(Self(Arc::new(grid)))
    }

    /// Check a proposed step without changing the parcel or water routing.
    #[must_use]
    pub fn clear(&self, a: Point, b: Point) -> bool {
        let grid = &self.0;
        !grid.cells_for(a, b).any(|cell| {
            grid.cells[cell]
                .iter()
                .any(|&i| touches(a, b, grid.edges[i]))
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pool_barrier_stops_bank_and_island_jumps() {
        let map = PoolBanks::new(&[
            [0., 0., 0., 1.],
            [1., 0., 1., 1.],
            [0.4, 0.4, 0.4, 0.6],
            [0.41, 0.4, 0.41, 0.6],
        ])
        .unwrap();
        assert!(!map.clear((0.1, 0.5), (-0.2, 0.5)));
        assert!(!map.clear((0.5, 0.5), (0.3, 0.5)));
        assert!(!map.clear((0.2, 0.4), (0.4, 0.4)));
        assert!(map.clear((0.3, 0.61), (0.5, 0.61)));
        assert!(map.clear((0.3, 0.5), (0.35, 0.5)));
        assert!(PoolBanks::new(&[]).is_none());
    }
}
