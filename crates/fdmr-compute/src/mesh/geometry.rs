//! The mesh itself (#83): its triangles and their sides, finding the
//! triangle holding a point, points and gradients within a triangle,
//! and following a straight move across triangles to where it ends or
//! leaves the mesh.

#[allow(clippy::wildcard_imports)]
use super::*;

impl MeshTracer {
    /// The triangle holding a point, if any.
    #[must_use]
    pub fn locate(&self, x: f64, y: f64) -> Option<usize> {
        self.grid
            .near(x, y)
            .iter()
            .copied()
            .find(|&t| self.inside(t, x, y))
    }

    /// A place in the mesh at or near (x, y): the point itself in the triangle
    /// holding it; else, of the triangles near it, the one whose nearest
    /// point is nearest, within `within` m, and that point moved a hair
    /// toward the triangle's centre, inside it. For what crosses into this
    /// mesh from another along a shared edge (#113), where rounding, or a
    /// coastline the two meshes draw differently, can leave it just outside.
    #[must_use]
    pub fn locate_near(&self, x: f64, y: f64, within: f64) -> Option<(usize, f64, f64)> {
        if let Some(t) = self.locate(x, y) {
            return Some((t, x, y));
        }
        let c = self.grid.cell;
        let mut best: Option<(usize, f64, f64)> = None;
        let mut bd = within;
        for dx in [-c, 0.0, c] {
            for dy in [-c, 0.0, c] {
                for &t in self.grid.near(x + dx, y + dy) {
                    let (qx, qy) = self.closest_in(t, x, y);
                    let d = (qx - x).hypot(qy - y);
                    if d <= bd {
                        bd = d;
                        best = Some((t, qx, qy));
                    }
                }
            }
        }
        let (t, qx, qy) = best?;
        let [a, b, cc] = self.topo.tri[t];
        let (xs, ys) = (&self.topo.x, &self.topo.y);
        let (mx, my) = (
            (xs[a] + xs[b] + xs[cc]) / 3.0,
            (ys[a] + ys[b] + ys[cc]) / 3.0,
        );
        for f in [1e-6, 1e-3, 0.1, 1.0] {
            let (px, py) = (qx + (mx - qx) * f, qy + (my - qy) * f);
            if self.inside(t, px, py) {
                return Some((t, px, py));
            }
        }
        None
    }

    /// The point of triangle `t` nearest (x, y).
    fn closest_in(&self, t: usize, x: f64, y: f64) -> (f64, f64) {
        if self.inside(t, x, y) {
            return (x, y);
        }
        let tri = self.topo.tri[t];
        let mut best = (f64::INFINITY, x, y);
        for e in 0..3 {
            let (a, b) = edge(&tri, e);
            let (ax, ay, bx, by) = (
                self.topo.x[a],
                self.topo.y[a],
                self.topo.x[b],
                self.topo.y[b],
            );
            let (ex, ey) = (bx - ax, by - ay);
            let len2 = (ex * ex + ey * ey).max(1e-12);
            let s = (((x - ax) * ex + (y - ay) * ey) / len2).clamp(0.0, 1.0);
            let (px, py) = (ax + s * ex, ay + s * ey);
            let d = (px - x).hypot(py - y);
            if d < best.0 {
                best = (d, px, py);
            }
        }
        (best.1, best.2)
    }

    pub(super) fn bary(&self, t: usize, x: f64, y: f64) -> [f64; 3] {
        let [a, b, c] = self.topo.tri[t];
        let (xs, ys) = (&self.topo.x, &self.topo.y);
        let l0 = ((xs[b] - x) * (ys[c] - y) - (xs[c] - x) * (ys[b] - y)) / self.area2[t];
        let l1 = ((xs[c] - x) * (ys[a] - y) - (xs[a] - x) * (ys[c] - y)) / self.area2[t];
        [l0, l1, 1.0 - l0 - l1]
    }

    pub(super) fn inside(&self, t: usize, x: f64, y: f64) -> bool {
        self.bary(t, x, y).iter().all(|&l| l >= -1e-9)
    }

    /// Follow a straight move from (x, y) in triangle `t` by (dx, dy).
    pub(super) fn walk(&self, t: usize, x: f64, y: f64, dx: f64, dy: f64, time: f64) -> MeshPlace {
        self.walk_hit(t, x, y, dx, dy, time, &mut None)
    }

    /// `walk`, also giving where it first met the land, if it did: the
    /// triangle, the point on its edge, and the land edge's two nodes.
    #[allow(clippy::too_many_arguments)]
    pub(super) fn walk_hit(
        &self,
        t: usize,
        x: f64,
        y: f64,
        dx: f64,
        dy: f64,
        time: f64,
        hit: &mut Option<ShoreHit>,
    ) -> MeshPlace {
        self.walk_hit_checked(t, x, y, dx, dy, time, hit, |_| true)
            .expect("unconditional triangle acceptance")
    }

    /// The same geometric walk, optionally rejecting a crossed triangle before
    /// entering it. The ordinary walker supplies an unconditional predicate.
    #[allow(clippy::too_many_arguments)]
    pub(super) fn walk_hit_checked(
        &self,
        mut t: usize,
        mut x: f64,
        mut y: f64,
        mut dx: f64,
        mut dy: f64,
        time: f64,
        hit: &mut Option<ShoreHit>,
        mut accept: impl FnMut(usize) -> bool,
    ) -> Result<MeshPlace, ()> {
        // The traversal bound covers both triangle crossings and reflections.
        // A separate small bounce limit would silently discard a legitimate
        // residual move in a narrow channel.
        for _ in 0..10_000 {
            if !accept(t) {
                return Err(());
            }
            let (tx, ty) = (x + dx, y + dy);
            if self.inside(t, tx, ty) {
                return Ok(MeshPlace::In(t, tx, ty));
            }
            // The edge the move leaves by: the first one the path crosses.
            let tri = self.topo.tri[t];
            let mut best: Option<(usize, f64)> = None;
            for e in 0..3 {
                let (a, b) = edge(&tri, e);
                let (ax, ay, bx, by) = (
                    self.topo.x[a],
                    self.topo.y[a],
                    self.topo.x[b],
                    self.topo.y[b],
                );
                // Is the target outside this edge (right of a→b)?
                let out = (bx - ax) * (ty - ay) - (by - ay) * (tx - ax);
                if out >= 0.0 {
                    continue;
                }
                // Where the path (x, y) + s (dx, dy) meets the edge's line.
                let den = (bx - ax) * dy - (by - ay) * dx;
                if den.abs() < 1e-30 {
                    continue;
                }
                let s = ((bx - ax) * (ay - y) - (by - ay) * (ax - x)) / den;
                let s = s.clamp(0.0, 1.0);
                if best.is_none_or(|(_, bs)| s < bs) {
                    best = Some((e, s));
                }
            }
            let Some((e, s)) = best else {
                return Ok(MeshPlace::In(t, x, y));
            };
            let (cx, cy) = (x + dx * s, y + dy * s);
            let (rx, ry) = (dx * (1.0 - s), dy * (1.0 - s));
            match self.sides[t][e] {
                Side::Tri(n) => {
                    // Step just inside the next triangle.
                    t = n;
                    x = cx + rx * 1e-9;
                    y = cy + ry * 1e-9;
                    dx = rx * (1.0 - 1e-9);
                    dy = ry * (1.0 - 1e-9);
                }
                Side::Sea => return Ok(MeshPlace::Gone(MeshFate::ToSea)),
                Side::Handoff(id) => {
                    return Ok(MeshPlace::Gone(MeshFate::Handoff {
                        id,
                        x: cx,
                        y: cy,
                        t: time,
                    }))
                }
                Side::Land => {
                    let (a, b) = edge(&tri, e);
                    let (ex, ey) = (
                        self.topo.x[b] - self.topo.x[a],
                        self.topo.y[b] - self.topo.y[a],
                    );
                    let len2 = ex * ex + ey * ey;
                    // Mirror what is left of the move in the edge.
                    let along = (rx * ex + ry * ey) / len2;
                    let (px, py) = (along * ex, along * ey);
                    dx = 2.0 * px - rx;
                    dy = 2.0 * py - ry;
                    // Continue from the actual contact. Moving toward the
                    // triangle's centroid would add a mesh-size-dependent
                    // displacement, including a spurious alongshore drift.
                    // A point on the edge is inside; its reflected residual
                    // points inward, or meets a second edge at a corner.
                    x = cx;
                    y = cy;
                    if hit.is_none() {
                        *hit = Some(ShoreHit { t, x, y, a, b });
                    }
                }
            }
        }
        Ok(MeshPlace::In(t, x, y))
    }

    /// The point in triangle `t` with barycentric weights `w1`, `w2` for its
    /// second and third nodes (as `parcels()` gives them), m.
    #[must_use]
    pub fn point(&self, t: usize, w1: f64, w2: f64) -> (f64, f64) {
        let n = self.topo.tri[t];
        let w0 = 1.0 - w1 - w2;
        let (xs, ys) = (&self.topo.x, &self.topo.y);
        (
            w0 * xs[n[0]] + w1 * xs[n[1]] + w2 * xs[n[2]],
            w0 * ys[n[0]] + w1 * ys[n[1]] + w2 * ys[n[2]],
        )
    }
}

/// What lies across one edge of a triangle.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Side {
    Tri(usize),
    Land,
    Sea,
    /// Passes to another reach: the handoff's id.
    Handoff(u32),
}

/// A mesh and its boundaries. Coordinates are planar, m.
#[derive(Debug, Clone)]
pub struct MeshTopology {
    pub x: Vec<f64>,
    pub y: Vec<f64>,
    /// Still-water depth at each node, m (positive down).
    pub depth: Vec<f64>,
    /// Counter-clockwise node triples.
    pub tri: Vec<[usize; 3]>,
    /// Boundary edges open to the sea, as node pairs (either order).
    pub open: Vec<(usize, usize)>,
    /// Boundary edges handed to another reach: node pair and handoff id.
    pub handoff: Vec<(usize, usize, u32)>,
}

/// Edge `e` of a triangle runs from its node `e` to node `e + 1`.
pub(super) fn edge(t: &[usize; 3], e: usize) -> (usize, usize) {
    (t[e], t[(e + 1) % 3])
}

/// The gradient (∂/∂x, ∂/∂y) of a field linear over a triangle, from its
/// values `f` at the triangle's corners `n` (nodes at `xs`, `ys`), `area2`
/// twice the triangle's area.
pub(super) fn tri_gradient(
    xs: &[f64],
    ys: &[f64],
    n: [usize; 3],
    f: &[f64],
    area2: f64,
) -> (f64, f64) {
    let gx = (f[n[0]] * (ys[n[1]] - ys[n[2]])
        + f[n[1]] * (ys[n[2]] - ys[n[0]])
        + f[n[2]] * (ys[n[0]] - ys[n[1]]))
        / area2;
    let gy = (f[n[0]] * (xs[n[2]] - xs[n[1]])
        + f[n[1]] * (xs[n[0]] - xs[n[2]])
        + f[n[2]] * (xs[n[1]] - xs[n[0]]))
        / area2;
    (gx, gy)
}

/// A point anywhere in triangle `t`, evenly by area: two uniform draws,
/// folded back into the triangle where they fall in its mirror image.
pub(super) fn random_in_triangle(topo: &MeshTopology, t: usize, rng: &mut Rng) -> (f64, f64) {
    let (mut a, mut b) = (rng.uniform(), rng.uniform());
    if a + b > 1.0 {
        (a, b) = (1.0 - a, 1.0 - b);
    }
    let n = topo.tri[t];
    let (xs, ys) = (&topo.x, &topo.y);
    (
        xs[n[0]] + a * (xs[n[1]] - xs[n[0]]) + b * (xs[n[2]] - xs[n[0]]),
        ys[n[0]] + a * (ys[n[1]] - ys[n[0]]) + b * (ys[n[2]] - ys[n[0]]),
    )
}

pub(super) fn key(a: usize, b: usize) -> (usize, usize) {
    (a.min(b), a.max(b))
}

/// A bucket grid over the triangles' bounding boxes, for finding which holds a point.
pub(super) struct Grid {
    pub(super) x0: f64,
    pub(super) y0: f64,
    pub(super) cell: f64,
    pub(super) nx: usize,
    pub(super) ny: usize,
    pub(super) cells: Vec<Vec<usize>>,
}

impl Grid {
    pub(super) fn new(topo: &MeshTopology) -> Self {
        let (mut x0, mut y0, mut x1, mut y1) = (f64::MAX, f64::MAX, f64::MIN, f64::MIN);
        for (&x, &y) in topo.x.iter().zip(&topo.y) {
            x0 = x0.min(x);
            y0 = y0.min(y);
            x1 = x1.max(x);
            y1 = y1.max(y);
        }
        #[allow(clippy::cast_precision_loss)]
        let cell = ((x1 - x0) * (y1 - y0) / topo.tri.len().max(1) as f64)
            .sqrt()
            .max(1.0)
            * 2.0;
        #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
        let (nx, ny) = (
            ((x1 - x0) / cell) as usize + 1,
            ((y1 - y0) / cell) as usize + 1,
        );
        let mut cells = vec![Vec::new(); nx * ny];
        for (i, t) in topo.tri.iter().enumerate() {
            let xs = t.map(|n| topo.x[n]);
            let ys = t.map(|n| topo.y[n]);
            #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
            let range = |lo: f64, hi: f64, o: f64, m: usize| {
                (((lo - o) / cell) as usize).min(m - 1)..=(((hi - o) / cell) as usize).min(m - 1)
            };
            for cx in range(
                xs.iter().copied().fold(f64::MAX, f64::min),
                xs.iter().copied().fold(f64::MIN, f64::max),
                x0,
                nx,
            ) {
                for cy in range(
                    ys.iter().copied().fold(f64::MAX, f64::min),
                    ys.iter().copied().fold(f64::MIN, f64::max),
                    y0,
                    ny,
                ) {
                    cells[cy * nx + cx].push(i);
                }
            }
        }
        Self {
            x0,
            y0,
            cell,
            nx,
            ny,
            cells,
        }
    }

    pub(super) fn near(&self, x: f64, y: f64) -> &[usize] {
        if x < self.x0 || y < self.y0 {
            return &[];
        }
        #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
        let (cx, cy) = (
            ((x - self.x0) / self.cell) as usize,
            ((y - self.y0) / self.cell) as usize,
        );
        if cx >= self.nx || cy >= self.ny {
            return &[];
        }
        &self.cells[cy * self.nx + cx]
    }
}

#[cfg(test)]
mod shoreline_tests {
    use super::*;

    fn rectangle(width: f64, height: f64, angle: f64, offset: (f64, f64)) -> MeshTracer {
        let (s, c) = angle.sin_cos();
        let local = [(0.0, 0.0), (width, 0.0), (width, height), (0.0, height)];
        let xy: Vec<_> = local
            .iter()
            .map(|&(x, y)| (offset.0 + c * x - s * y, offset.1 + s * x + c * y))
            .collect();
        MeshTracer::new(
            MeshTopology {
                x: xy.iter().map(|p| p.0).collect(),
                y: xy.iter().map(|p| p.1).collect(),
                depth: vec![5.0; 4],
                tri: vec![[0, 1, 2], [0, 2, 3]],
                open: Vec::new(),
                handoff: Vec::new(),
            },
            0.0,
            1,
            0.0,
        )
    }

    fn reflected(x: f64, width: f64) -> f64 {
        let r = x.rem_euclid(2.0 * width);
        r.min(2.0 * width - r)
    }

    #[test]
    fn reflected_segment_keeps_endpoint_and_first_shore_contact() {
        let t = rectangle(100.0, 20.0, 0.0, (0.0, 0.0));
        let (x, y, dx, dy) = (10.0, 2.0, 20.0, -6.0);
        let tri = t.locate(x, y).unwrap();
        let mut hit = None;
        let MeshPlace::In(_, end_x, end_y) = t.walk_hit(tri, x, y, dx, dy, 60.0, &mut hit) else {
            panic!("a reflecting rectangle cannot lose its parcel");
        };
        assert!((end_x - 30.0).abs() < 1e-9, "alongshore drift: {end_x}");
        assert!((end_y - 4.0).abs() < 1e-9, "normal shift: {end_y}");
        let hit = hit.unwrap();
        assert!((hit.x - (10.0 + 20.0 / 3.0)).abs() < 1e-9);
        assert!(hit.y.abs() < 1e-9);
    }

    #[test]
    fn narrow_channel_preserves_moves_with_more_than_nine_reflections() {
        let t = rectangle(100.0, 1.0, 0.0, (0.0, 0.0));
        let tri = t.locate(20.0, 0.25).unwrap();
        let MeshPlace::In(_, x, y) = t.walk(tri, 20.0, 0.25, 10.0, 25.0, 60.0) else {
            panic!("a reflecting rectangle cannot lose its parcel");
        };
        assert!((x - 30.0).abs() < 1e-9, "truncated along-channel move: {x}");
        assert!((y - 0.75).abs() < 1e-9, "truncated reflected move: {y}");
    }

    #[test]
    fn reflection_matches_closed_form_after_rotation_and_large_translation() {
        for (angle, offset) in [(0.0_f64, (0.0, 0.0)), (0.37, (2_000_000.0, -3_000_000.0))] {
            let t = rectangle(100.0, 20.0, angle, offset);
            let (s, c) = angle.sin_cos();
            let point = |x: f64, y: f64| (offset.0 + c * x - s * y, offset.1 + s * x + c * y);
            for (x0, y0, dx, dy) in [
                (10.0, 2.0, 20.0, -6.0),
                (10.0, 2.0, 350.0, 245.0),
                (10.0, 10.0, 10.0, -10.0),
                (10.0, 10.0, -20.0, -20.0),
                (20.0, 0.0, 50.0, 0.0),
                (0.0, 0.0, -20.0, -5.0),
            ] {
                let (x, y) = point(x0, y0);
                let tri = t.locate(x, y).unwrap();
                let MeshPlace::In(out_tri, out_x, out_y) =
                    t.walk(tri, x, y, c * dx - s * dy, s * dx + c * dy, 60.0)
                else {
                    panic!("a reflecting rectangle cannot lose its parcel");
                };
                let expected = point(reflected(x0 + dx, 100.0), reflected(y0 + dy, 20.0));
                assert!(
                    (out_x - expected.0).hypot(out_y - expected.1) < 2e-7,
                    "angle {angle}, start {x0},{y0}, move {dx},{dy}: {out_x},{out_y} vs {expected:?}"
                );
                assert!(t.inside(out_tri, out_x, out_y));
            }
        }
    }

    #[test]
    fn partitioned_reflected_path_keeps_its_remaining_distance() {
        // A physical billiard path retains its reflected direction between
        // partitions; restarting the incident normal velocity would instead
        // describe a different forcing. This oracle is an unfolded rectangle.
        for dt in [60.0, 30.0, 15.0] {
            let t = rectangle(100.0, 1.0, 0.0, (0.0, 0.0));
            let mut place = MeshPlace::In(t.locate(10.0, 0.25).unwrap(), 10.0, 0.25);
            let mut time = 0.0;
            while time < 180.0 {
                let direction = if (0.25_f64 + 1.5 * time).rem_euclid(2.0) < 1.0 {
                    1.0
                } else {
                    -1.0
                };
                let MeshPlace::In(tri, x, y) = place else {
                    panic!("a reflecting rectangle cannot lose its parcel");
                };
                place = t.walk(tri, x, y, 0.03 * dt, direction * 1.5 * dt, time + dt);
                time += dt;
            }
            let MeshPlace::In(_, x, y) = place else {
                panic!("a reflecting rectangle cannot lose its parcel");
            };
            assert!((x - 15.4).abs() < 1e-8, "dt {dt}: {x}");
            assert!((y - 0.25).abs() < 1e-8, "dt {dt}: {y}");
        }
    }

    #[test]
    fn shore_advection_has_no_alongshore_drift_from_timestep_refinement() {
        let mut errors = Vec::new();
        for dt in [60.0, 30.0, 15.0] {
            // Constant forcing into a reflecting shore remains sensitive in
            // the normal direction at finite dt. Its tangential displacement
            // is nevertheless exactly u*T, independent of mesh size or dt.
            let mut t = rectangle(10_000.0, 5_000.0, 0.0, (2_000_000.0, -3_000_000.0));
            let now = Now {
                u: vec![0.1; 4],
                v: vec![-0.1; 4],
                h: vec![5.0; 4],
                transport: None,
            };
            let mut place = MeshPlace::In(
                t.locate(2_001_000.0, -2_999_999.5).unwrap(),
                2_001_000.0,
                -2_999_999.5,
            );
            let mut time = 0.0;
            while time < 14_400.0 {
                place = t.advance(place, dt, &now, 0.0, time + dt);
                time += dt;
            }
            let MeshPlace::In(_, x, _) = place else {
                panic!("the test path is well inside the rectangle ends");
            };
            errors.push((dt, x - 2_002_440.0));
        }
        println!("shore-advection alongshore errors (step seconds, metres): {errors:?}");
        assert!(
            errors.iter().all(|(_, error)| error.abs() < 2e-7),
            "{errors:?}"
        );
    }
}
