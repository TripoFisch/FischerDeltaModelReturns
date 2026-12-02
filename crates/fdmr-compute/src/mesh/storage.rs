//! Tidal marsh and flats beside the mesh (#134): storage the tide fills and
//! drains through a mouth on the mesh (`fdmr_math::tidal_storage`). A
//! parcel within a unit's reach of its mouth goes in at the rate the water
//! there does over a rising tide; a stored parcel waits, well mixed with the
//! unit's water, and comes back out at its mouth at the rate the water does
//! as the tide falls. A stored parcel is in the water (the marsh's), and
//! breaks down there as it would in the mesh's water at the mouth.

#[allow(clippy::wildcard_imports)]
use super::*;
use fdmr_math::tidal_storage::{self, Storage};

/// A unit of storage beside the mesh: its mouth (a node, and a place just
/// inside a triangle at it), the reach about the mouth from which it takes
/// its water, m, and its water against the mesh's level there.
#[derive(Debug, Clone)]
pub struct StorageUnit {
    pub node: usize,
    pub reach: f64,
    pub storage: Storage,
    pub(super) at: (usize, f64, f64),
}

/// Each unit's exchange over a step: its mean flow in (m³/s), its water at the
/// step's start, and the mesh's water within its reach of its mouth (m³).
pub(super) struct Exchange {
    pub(super) q: f64,
    pub(super) held: f64,
    pub(super) near: f64,
}

impl MeshTracer {
    /// Storage beside the mesh: per unit, its mouth's node, its reach (m),
    /// and its table of levels (m, on the mesh's datum) and the water it holds
    /// at each (m³). Replaces any units given before; parcels stored in them
    /// come back out at once.
    ///
    /// # Panics
    /// If a node is not one of the mesh's, or a table's levels and volumes
    /// differ in length or have fewer than two rows.
    pub fn set_storage(&mut self, units: &[(usize, f64, Vec<f64>, Vec<f64>)]) {
        for p in &mut self.parcels {
            p.stored = None;
        }
        self.storage = units
            .iter()
            .map(|(node, reach, levels, volumes)| {
                assert!(
                    *node < self.topo.x.len(),
                    "a storage unit's mouth is not a node of the mesh"
                );
                assert!(
                    levels.len() == volumes.len() && levels.len() >= 2,
                    "a storage table of two rows or more"
                );
                // A place just inside a triangle at the mouth's node.
                let t = (0..self.topo.tri.len())
                    .find(|&t| self.topo.tri[t].contains(node))
                    .expect("every node is in a triangle");
                let (cx, cy) = self.triangle_centre(t);
                let (x, y) = (
                    0.9 * self.topo.x[*node] + 0.1 * cx,
                    0.9 * self.topo.y[*node] + 0.1 * cy,
                );
                StorageUnit {
                    node: *node,
                    reach: reach.max(1.0),
                    storage: Storage {
                        levels: levels.clone(),
                        volumes: volumes.clone(),
                    },
                    at: (t, x, y),
                }
            })
            .collect();
    }

    /// The water each unit holds at `t`, m³, by the mesh's level at its mouth.
    #[must_use]
    pub fn storage_water(&self, t: f64) -> Vec<f64> {
        let Some(level) = self.fields.at(t, "level") else {
            return vec![0.0; self.storage.len()];
        };
        self.storage
            .iter()
            .map(|u| {
                let l = level[u.node];
                if l.is_nan() {
                    0.0
                } else {
                    u.storage.volume(l)
                }
            })
            .collect()
    }

    /// The parcels' mass stored in each unit, kg.
    #[must_use]
    pub fn stored_mass(&self) -> Vec<f64> {
        let mut out = vec![0.0; self.storage.len()];
        for p in &self.parcels {
            if let (Some(u), MeshPlace::In(..)) = (p.stored, p.place) {
                out[usize::from(u)] += p.mass;
            }
        }
        out
    }

    /// Each unit's exchange over the step from `t0` to `t1`.
    pub(super) fn storage_exchange(&self, t0: f64, t1: f64, now: &Now) -> Vec<Exchange> {
        let (Some(a), Some(b)) = (self.fields.at(t0, "level"), self.fields.at(t1, "level")) else {
            return Vec::new();
        };
        self.storage
            .iter()
            .map(|u| {
                let (l0, l1) = (a[u.node], b[u.node]);
                if l0.is_nan() || l1.is_nan() {
                    return Exchange {
                        q: 0.0,
                        held: 0.0,
                        near: 0.0,
                    };
                }
                let h = now.h[u.node].max(0.0);
                Exchange {
                    q: tidal_storage::exchange(&u.storage, l0, l1, t1 - t0),
                    held: u.storage.volume(l0),
                    near: std::f64::consts::PI * u.reach * u.reach * h,
                }
            })
            .collect()
    }

    /// Whether a parcel in the water at `place` goes into a unit's storage
    /// over a step of `dt` s, and which: the first unit whose reach it is in,
    /// filling.
    pub(super) fn goes_into_storage(
        &mut self,
        place: MeshPlace,
        ex: &[Exchange],
        dt: f64,
    ) -> Option<usize> {
        let MeshPlace::In(_, x, y) = place else {
            return None;
        };
        let k = self.storage.iter().zip(ex).position(|(u, e)| {
            e.q > 0.0 && (self.topo.x[u.node] - x).hypot(self.topo.y[u.node] - y) <= u.reach
        })?;
        let e = &ex[k];
        tidal_storage::switch(false, e.q, e.near, e.held, dt, &mut self.rng).then_some(k)
    }

    /// Whether a parcel stored in unit `k` stays in over a step of `dt` s.
    pub(super) fn stays_stored(&mut self, k: usize, ex: &[Exchange], dt: f64) -> bool {
        ex.get(k)
            .is_none_or(|e| tidal_storage::switch(true, e.q, e.near, e.held, dt, &mut self.rng))
    }

    /// A unit's mouth, as a place in the water.
    pub(super) fn mouth(&self, k: usize) -> MeshPlace {
        let (t, x, y) = self.storage[k].at;
        MeshPlace::In(t, x, y)
    }
}
