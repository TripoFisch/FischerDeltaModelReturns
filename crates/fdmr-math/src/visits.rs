//! Where a parcel has been (issues #162 and #197): one definition of crossing
//! an area's boundary and coming back, shared by the mass balance's "come
//! into the Bay" and the transport time scales.
//!
//! An area is a set of places (a mesh's triangles, a network's channels),
//! numbered 0 to `AREAS - 1`; a place lies in any number of areas, given as a
//! bit mask (bit k for area k). A parcel is in an area when its place at the
//! end of a step lies in it. It enters the area when it is in it and was not
//! at the end of its previous step, and leaves it the other way round. Over a
//! step, half its length is counted to the areas it was in at the start and
//! half to those it is in at the end (the trapezoid rule), so a stay of many
//! steps counts its whole length from entry to exit. A
//! parcel that leaves the reach it is in (to the sea, to another reach) is in
//! no area of that reach. The record goes with the parcel from reach to reach,
//! so one that leaves for another reach and comes back is the same parcel
//! coming back, not a new one.
//!
//! From the record, for each area it entered (the transport time scales of
//! Monsen et al. 2002, ref:monsen2002, as de Brye et al. 2012,
//! ref:debrye2012, and de Brauwere et al. 2011, ref:debrauwere2011, use them):
//! - its residence time: from when it first came in until it first left;
//! - its exposure time: all the time it spent inside, returns included;
//! - the return coefficient of many parcels: the share of their exposure time
//!   spent inside after they first left, (exposure - residence) / exposure.

/// How many areas a region can name.
pub const AREAS: usize = 8;

/// A parcel's visits to the areas (the module's definition).
#[derive(Debug, Clone, Copy)]
pub struct Visits {
    /// The areas it is in now (at the end of its last step).
    pub now: u8,
    /// The areas it has ever been in.
    pub ever: u8,
    /// When it first came into each area, s; NaN if it never has.
    pub first_in: [f64; AREAS],
    /// When it first left each area after coming in, s; NaN while it has not.
    pub first_out: [f64; AREAS],
    /// The time it has spent inside each area, s.
    pub inside_s: [f64; AREAS],
    /// How many times it came back into each area after leaving it.
    pub returns: [u16; AREAS],
    /// A label its release gave it, kept with it (0 for none): a run that
    /// seeds many groups of parcels tells them apart by it across reaches.
    pub tag: u32,
}

impl Default for Visits {
    fn default() -> Self {
        Self {
            now: 0,
            ever: 0,
            first_in: [f64::NAN; AREAS],
            first_out: [f64::NAN; AREAS],
            inside_s: [0.0; AREAS],
            returns: [0; AREAS],
            tag: 0,
        }
    }
}

impl PartialEq for Visits {
    /// Equal records (NaN equal to NaN: a time not yet reached).
    fn eq(&self, o: &Self) -> bool {
        let same = |a: &[f64; AREAS], b: &[f64; AREAS]| {
            a.iter().zip(b).all(|(x, y)| x.to_bits() == y.to_bits())
        };
        self.now == o.now
            && self.ever == o.ever
            && same(&self.first_in, &o.first_in)
            && same(&self.first_out, &o.first_out)
            && same(&self.inside_s, &o.inside_s)
            && self.returns == o.returns
            && self.tag == o.tag
    }
}

fn bits(mask: u8) -> impl Iterator<Item = usize> {
    (0..AREAS).filter(move |k| mask & (1 << k) != 0)
}

impl Visits {
    /// The parcel ended a step of `dt` s at time `t` in the areas `mask`.
    /// Returns the areas it came into for the first time.
    pub fn at(&mut self, mask: u8, t: f64, dt: f64) -> u8 {
        let half = 0.5 * dt.max(0.0);
        for k in bits(mask) {
            self.inside_s[k] += half;
        }
        for k in bits(self.now) {
            self.inside_s[k] += half;
        }
        for k in bits(mask & !self.now) {
            if self.first_in[k].is_nan() {
                self.first_in[k] = t;
            } else {
                self.returns[k] = self.returns[k].saturating_add(1);
            }
        }
        for k in bits(self.now & !mask) {
            if self.first_out[k].is_nan() {
                self.first_out[k] = t;
            }
        }
        let first = mask & !self.ever;
        self.ever |= mask;
        self.now = mask;
        first
    }

    /// It left the reach's water (to the sea, pumped out, handed on) on a
    /// step of `dt` s ending at `t`: in none of the reach's areas from then on.
    pub fn gone(&mut self, t: f64, dt: f64) {
        self.at(0, t, dt);
    }

    /// Its residence time in area `k` by time `now`, s, and whether it is
    /// final (it has left); None if it never came in. While it has not left,
    /// the time so far, which the residence time is at least.
    #[must_use]
    pub fn residence(&self, k: usize, now: f64) -> Option<(f64, bool)> {
        let a = self.first_in[k];
        if a.is_nan() {
            return None;
        }
        let b = self.first_out[k];
        Some(if b.is_nan() {
            ((now - a).max(0.0), false)
        } else {
            ((b - a).max(0.0), true)
        })
    }
}

/// Log-spaced bins for the time scales' quantiles: `PER_DECADE` to a factor
/// of ten from `BIN_FROM_S`, over six factors of ten (a minute to about two
/// years), so each is placed to within about 10% (FDMR's).
pub const PER_DECADE: usize = 24;
pub const BINS: usize = 6 * PER_DECADE;
pub const BIN_FROM_S: f64 = 60.0;

fn bin(s: f64) -> usize {
    if s <= BIN_FROM_S {
        return 0;
    }
    #[allow(
        clippy::cast_possible_truncation,
        clippy::cast_sign_loss,
        clippy::cast_precision_loss
    )]
    let k = ((s / BIN_FROM_S).log10() * PER_DECADE as f64) as usize;
    k.min(BINS - 1)
}

/// The middle of bin `k`, s (geometric).
#[must_use]
pub fn bin_mid(k: usize) -> f64 {
    #[allow(clippy::cast_precision_loss)]
    let e = (k as f64 + 0.5) / PER_DECADE as f64;
    BIN_FROM_S * 10f64.powf(e)
}

/// Many parcels' visits to one area, summed: mergeable across reaches and
/// over the parcels whose records were let go.
#[derive(Debug, Clone, PartialEq)]
pub struct VisitTally {
    /// Parcels that came into the area.
    pub parcels: u64,
    /// Of those, the ones that have left it at least once.
    pub left: u64,
    /// Of those, the ones that came back at least once.
    pub returned: u64,
    /// Of those that came in, the ones in it now.
    pub inside: u64,
    /// Of those that came in, the ones still in the region's water, whose
    /// exposure time can still grow (the rest left the region for good).
    pub open: u64,
    /// The residence times summed, s (those not yet left counted at their time so far).
    pub residence_s: f64,
    /// The exposure times summed, s.
    pub exposure_s: f64,
    /// Final residence times by bin (`bin_mid`).
    pub residence_bins: Vec<u32>,
    /// Exposure times so far by bin.
    pub exposure_bins: Vec<u32>,
}

impl Default for VisitTally {
    fn default() -> Self {
        Self {
            parcels: 0,
            left: 0,
            returned: 0,
            inside: 0,
            open: 0,
            residence_s: 0.0,
            exposure_s: 0.0,
            residence_bins: vec![0; BINS],
            exposure_bins: vec![0; BINS],
        }
    }
}

impl VisitTally {
    /// One parcel's record for area `k` at time `now`; `open`: it is still
    /// in the region's water.
    pub fn add(&mut self, v: &Visits, k: usize, now: f64, open: bool) {
        let Some((res, done)) = v.residence(k, now) else {
            return;
        };
        self.parcels += 1;
        self.residence_s += res;
        self.exposure_s += v.inside_s[k];
        self.exposure_bins[bin(v.inside_s[k])] += 1;
        if done {
            self.left += 1;
            self.residence_bins[bin(res)] += 1;
        }
        if v.returns[k] > 0 {
            self.returned += 1;
        }
        if v.now & (1 << k) != 0 {
            self.inside += 1;
        }
        if open {
            self.open += 1;
        }
    }

    pub fn merge(&mut self, o: &Self) {
        self.parcels += o.parcels;
        self.left += o.left;
        self.returned += o.returned;
        self.inside += o.inside;
        self.open += o.open;
        self.residence_s += o.residence_s;
        self.exposure_s += o.exposure_s;
        for (a, b) in self.residence_bins.iter_mut().zip(&o.residence_bins) {
            *a += b;
        }
        for (a, b) in self.exposure_bins.iter_mut().zip(&o.exposure_bins) {
            *a += b;
        }
    }

    /// The `q` quantile of the residence time, s, the parcels that have not
    /// left counted as staying longest: None if it falls among them.
    #[must_use]
    pub fn residence_quantile(&self, q: f64) -> Option<f64> {
        quantile(&self.residence_bins, self.parcels, q)
    }

    /// The `q` quantile of the exposure time so far, s.
    #[must_use]
    pub fn exposure_quantile(&self, q: f64) -> Option<f64> {
        quantile(&self.exposure_bins, self.parcels, q)
    }

    /// The return coefficient: the share of the exposure time spent inside
    /// after first leaving (ref:debrauwere2011); None for no exposure.
    #[must_use]
    pub fn return_coefficient(&self) -> Option<f64> {
        (self.exposure_s > 0.0)
            .then(|| ((self.exposure_s - self.residence_s) / self.exposure_s).clamp(0.0, 1.0))
    }
}

fn quantile(bins: &[u32], n: u64, q: f64) -> Option<f64> {
    if n == 0 {
        return None;
    }
    #[allow(
        clippy::cast_precision_loss,
        clippy::cast_possible_truncation,
        clippy::cast_sign_loss
    )]
    let rank = ((q.clamp(0.0, 1.0) * n as f64).ceil() as u64).max(1);
    let mut seen = 0u64;
    for (k, &c) in bins.iter().enumerate() {
        seen += u64::from(c);
        if seen >= rank {
            return Some(bin_mid(k));
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_parcel_that_leaves_and_comes_back_is_one_parcel_coming_back() {
        let mut v = Visits::default();
        // Comes in at 60 s, out at 180 s, back at 300 s, out at 420 s; area 0.
        assert_eq!(v.at(0, 0.0, 0.0), 0);
        assert_eq!(v.at(1, 60.0, 60.0), 1); // first time in
        assert_eq!(v.at(1, 120.0, 60.0), 0);
        assert_eq!(v.at(0, 180.0, 60.0), 0);
        assert_eq!(v.at(0, 240.0, 60.0), 0);
        assert_eq!(v.at(1, 300.0, 60.0), 0); // back: not a first entry
        assert_eq!(v.at(1, 360.0, 60.0), 0);
        v.gone(420.0, 60.0);
        assert_eq!(v.returns[0], 1);
        assert_eq!(v.residence(0, 1e9), Some((120.0, true)));
        assert!((v.inside_s[0] - 240.0).abs() < 1e-9);
        assert_eq!(v.residence(1, 1e9), None);
    }

    #[test]
    fn nested_areas_are_kept_apart() {
        let mut v = Visits::default();
        v.at(0b11, 0.0, 0.0); // in the Bay and in one of its bays
        v.at(0b01, 60.0, 60.0); // left the bay, still in the Bay
        assert_eq!(v.residence(1, 120.0), Some((60.0, true)));
        assert_eq!(v.residence(0, 120.0), Some((120.0, false)));
    }

    #[test]
    fn tally_quantiles_and_return_coefficient() {
        let mut t = VisitTally::default();
        // Ten parcels: residence 1 h each, exposure 2 h each: half the time after a return.
        for _ in 0..10 {
            let mut v = Visits::default();
            v.at(1, 0.0, 0.0);
            v.at(0, 3600.0, 3600.0); // half of this step inside
            v.at(1, 7200.0, 3600.0); // and half of this
            v.at(1, 10_800.0, 3600.0);
            t.add(&v, 0, 20_000.0, true);
        }
        assert_eq!(
            (t.parcels, t.left, t.returned, t.inside, t.open),
            (10, 10, 10, 10, 10)
        );
        let r = t.return_coefficient().unwrap();
        assert!((r - 0.5).abs() < 1e-9, "{r}");
        let m = t.residence_quantile(0.5).unwrap();
        assert!((m / 3600.0 - 1.0).abs() < 0.1, "{m}");
        let e = t.exposure_quantile(0.5).unwrap();
        assert!((e / 7200.0 - 1.0).abs() < 0.1, "{e}");
        // Merged with as many that never left: the median residence lies among them.
        let mut u = VisitTally::default();
        for _ in 0..11 {
            let mut v = Visits::default();
            v.at(1, 0.0, 0.0);
            u.add(&v, 0, 20_000.0, true);
        }
        t.merge(&u);
        assert_eq!(t.residence_quantile(0.5), None);
        assert!(t.residence_quantile(0.25).is_some());
    }
}
