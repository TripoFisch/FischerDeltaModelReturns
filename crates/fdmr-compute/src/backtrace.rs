//! Where the water came from (issue #196): parcels traced backward in time
//! from a place and a moment, on the same stored flows, through every reach
//! that can carry them back.
//!
//! Each reach runs its parcels back on its flow reversed (`MeshTracer::
//! step_back_to`, `NetworkTracer::step_back_to`); the region hands them across
//! the same joins as forward (`Region::step_back_to`). Reversing a random walk
//! flips only its advection: the dispersion and its drift terms stay as they
//! are (Anderson 1982, ref:anderson1982; Thomson 1987, ref:thomson1987;
//! Flesch, Wilson and Yee 1995, ref:flesch1995). At a junction, water traced
//! back goes up one of the ways water came in, in proportion to its flow (a
//! junction is well mixed); in a pool, back out by one of its inflows at the
//! rate water came in. A parcel that reaches where water comes into the
//! region (the open sea, or a junction's or pool's inflow: a river, a drain,
//! a boundary flow) has found its source, and is booked there with when it
//! came in.
//!
//! Only what is conservative can be traced back this way: decay, settling and
//! uptake are not run backward (reversing them is not well posed), so each
//! parcel keeps its share of the water, and the shares at a lag (in the
//! water, by area, and from each source so far) add up to the whole.

/// Where water traced back came into the region, from one reach.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Source {
    /// From the sea: a mesh's open edge, or a network's sea boundary.
    Sea,
    /// A network's inflow from outside at this junction, or pool (the
    /// number of junctions plus its index).
    Inflow(usize),
}

/// A parcel traced back to its source: where, when it came in (s), and the
/// share of the water it is (its mass), with its release's label.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Arrival {
    pub source: Source,
    pub t: f64,
    pub mass: f64,
    pub tag: u32,
}
