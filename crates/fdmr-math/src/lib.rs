//! The math library (specification section 4.1).
//!
//! Pure calculation, with nothing about any place in it: no station numbers,
//! channel numbers, names or coordinates. SI units throughout. Each component
//! is tested against textbook cases.

pub mod anderson;
pub mod biology;
pub mod certainty;
pub mod confluence;
pub mod decay;
pub mod dispersion;
pub mod fate;
pub mod geometry;
pub mod ice;
#[cfg(feature = "layered")]
pub mod layered;
pub mod parcel;
pub mod rng;
pub mod routing;
pub mod saint_venant;
pub mod salinity;
pub mod sediment;
pub mod shallow2d;
pub mod signal;
pub mod thermal;
pub mod tidal_storage;
pub mod visits;
pub mod waves;

/// Gravitational acceleration, m/s².
pub const G: f64 = 9.81;
