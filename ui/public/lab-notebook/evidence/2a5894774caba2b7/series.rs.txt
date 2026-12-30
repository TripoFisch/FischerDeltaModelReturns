//! Day files: a reach's published fields over time, read and interpolated
//! (docs/format.md). Shared by the network and mesh tracers.

use fdmr_format::{FieldFile, FormatError};
use fdmr_math::signal::GodinFilter;
use std::cell::RefCell;
use std::collections::HashMap;

/// A reach's day files of one kind (such as a network's channels, or a mesh's nodes).
#[derive(Debug, Default)]
pub(crate) struct Series {
    pub(crate) elements: usize,
    days: Vec<FieldFile>,
    /// Each field's mean per element over the days held (`mean`), worked out
    /// when first asked for and kept until a day is added.
    means: RefCell<HashMap<String, Vec<f64>>>,
}

/// Borrowed rows of the compensated transport at one time. Keeping the rows
/// together lets a three-node particle sample avoid a temporary heap vector.
enum TransportSample<'a> {
    Knot {
        hi: &'a [f32],
        lo: &'a [f32],
    },
    Interval {
        hi: &'a [f32],
        lo: &'a [f32],
        end_hi: &'a [f32],
        end_lo: &'a [f32],
        bubble_hi: &'a [f32],
        bubble_lo: &'a [f32],
        fraction: f64,
    },
}

impl TransportSample<'_> {
    fn value(&self, n: usize) -> f64 {
        match self {
            Self::Knot { hi, lo } => f64::from(hi[n]) + f64::from(lo[n]),
            Self::Interval {
                hi,
                lo,
                end_hi,
                end_lo,
                bubble_hi,
                bubble_lo,
                fraction: f,
            } => {
                let a = f64::from(hi[n]) + f64::from(lo[n]);
                let b = f64::from(end_hi[n]) + f64::from(end_lo[n]);
                let bubble = f64::from(bubble_hi[n]) + f64::from(bubble_lo[n]);
                a * (1.0 - f) + b * f + 4.0 * f * (1.0 - f) * bubble
            }
        }
    }
}

/// The name a layer of a layered field goes by once split (`split_layers`):
/// `<field>@<layer>`, layers counted from 0 at the surface.
#[must_use]
pub(crate) fn layer_name(field: &str, layer: usize) -> String {
    format!("{field}@{layer}")
}

/// A field file with several layers (a 3D field file, docs/format.md) as one
/// with a single layer, each layer of each field its own field
/// (`layer_name`), so that a layer is shown as any one-layer field is.
#[must_use]
pub(crate) fn split_layers(f: &FieldFile) -> FieldFile {
    let (n, layers) = (f.elements as usize, f.layers as usize);
    let mut fields = Vec::with_capacity(f.fields.len() * layers);
    for fld in &f.fields {
        for k in 0..layers {
            let values = (0..f.steps as usize)
                .flat_map(|s| {
                    let at = (s * layers + k) * n;
                    fld.values[at..at + n].iter().copied()
                })
                .collect();
            fields.push(fdmr_format::Field {
                name: layer_name(&fld.name, k),
                unit: fld.unit.clone(),
                encoding: fld.encoding,
                values,
            });
        }
    }
    FieldFile {
        reach: f.reach.clone(),
        dims: f.dims.min(2),
        elements: f.elements,
        layers: 1,
        steps: f.steps,
        t0: f.t0,
        step_s: f.step_s,
        fields,
    }
}

impl Series {
    /// Corrected fields require one unambiguous clock. Loading out of order is
    /// allowed; overlapping/duplicate knots and changing step sizes are not.
    pub(crate) fn check_transport_clock(&self, f: &FieldFile) -> Result<(), FormatError> {
        let end = |day: &FieldFile| {
            i64::from(day.steps.saturating_sub(1))
                .checked_mul(i64::from(day.step_s))
                .and_then(|duration| day.t0.checked_add(duration))
                .ok_or_else(|| FormatError::Invalid("transport clock overflow".into()))
        };
        let last = end(f)?;
        for day in &self.days {
            if day.step_s != f.step_s || (f.t0 <= end(day)? && day.t0 <= last) {
                return Err(FormatError::Invalid(
                    "overlapping knots or changing transport clock".into(),
                ));
            }
        }
        Ok(())
    }
    pub(crate) fn load_day(
        &mut self,
        bytes: &[u8],
        needs: &[&str],
        elements: usize,
    ) -> Result<(), FormatError> {
        let f = FieldFile::read_from(&mut &bytes[..])?;
        self.insert_checked(f, needs, elements)
    }

    /// Check the receiving topology and required fields before changing state.
    /// A rejected first file must not prevent a later valid retry.
    pub(crate) fn insert_checked(
        &mut self,
        f: FieldFile,
        needs: &[&str],
        elements: usize,
    ) -> Result<(), FormatError> {
        if f.elements as usize != elements {
            return Err(FormatError::Invalid(format!(
                "field file has {} elements, expected {elements}",
                f.elements
            )));
        }
        for name in needs {
            if f.field(name).is_none() {
                return Err(FormatError::Invalid(format!(
                    "day file has no {name} field"
                )));
            }
        }
        if !self.days.is_empty() && f.elements as usize != self.elements {
            return Err(FormatError::Invalid(
                "day files disagree about the number of elements".into(),
            ));
        }
        self.insert(f);
        Ok(())
    }

    /// Add a day already read and checked, in time order.
    pub(crate) fn insert(&mut self, f: FieldFile) {
        self.elements = f.elements as usize;
        let at = self.days.partition_point(|d| d.t0 < f.t0);
        self.days.insert(at, f);
        self.means.get_mut().clear();
    }

    /// Whether no day is held.
    pub(crate) fn is_empty(&self) -> bool {
        self.days.is_empty()
    }

    /// Let go of the days that end at or before `t`, s: the viewer holds
    /// only a window of days about the time shown (#182). Whether any went.
    pub(crate) fn forget_before(&mut self, t: f64) -> bool {
        let held = self.days.len();
        #[allow(clippy::cast_precision_loss)]
        self.days
            .retain(|d| d.t0 as f64 + f64::from(d.step_s) * f64::from(d.steps) > t);
        if self.days.len() == held {
            return false;
        }
        self.days.shrink_to_fit();
        self.means.get_mut().clear();
        true
    }

    /// The day and step at or before `t`, and how far to the next step (0..1).
    fn locate(&self, t: f64) -> Option<(usize, usize, f64)> {
        #[allow(clippy::cast_precision_loss)]
        let d = self
            .days
            .partition_point(|d| d.t0 as f64 <= t)
            .checked_sub(1)?;
        let day = &self.days[d];
        #[allow(clippy::cast_precision_loss)]
        let pos = (t - day.t0 as f64) / f64::from(day.step_s);
        #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
        let i = pos.floor() as usize;
        if i >= day.steps as usize {
            return Some((d, day.steps as usize - 1, 0.0));
        }
        Some((d, i, pos - pos.floor()))
    }

    /// Step `i` of day `d`, or the next day's first step when `i` is one past the
    /// end; `None` where that day has no field of this name.
    fn row(&self, d: usize, i: usize, name: &str) -> Option<&[f32]> {
        let (day, i) = if i >= self.days[d].steps as usize && d + 1 < self.days.len() {
            (&self.days[d + 1], 0)
        } else {
            (&self.days[d], i.min(self.days[d].steps as usize - 1))
        };
        let v = &day.field(name)?.values;
        v.get(i * self.elements..(i + 1) * self.elements)
    }

    /// The time of the first step held, s; `None` with no days.
    pub(crate) fn start(&self) -> Option<f64> {
        #[allow(clippy::cast_precision_loss)]
        self.days.first().map(|d| d.t0 as f64)
    }

    /// The time of the last step held, s; `None` with no days.
    pub(crate) fn end(&self) -> Option<f64> {
        let d = self.days.last()?;
        #[allow(clippy::cast_precision_loss)]
        Some(d.t0 as f64 + f64::from(d.step_s) * f64::from(d.steps.saturating_sub(1)))
    }

    /// A copy with every field tidally filtered (Godin's filter, ref:godin1972), element by
    /// element, across all the days held taken as one series: the flow with
    /// the tides taken out, for showing net flow (specification 3.5). An
    /// element with a missing value anywhere is copied unfiltered.
    pub(crate) fn tidal_mean(&self) -> Series {
        let mut out = Series {
            elements: self.elements,
            days: self.days.clone(),
            means: RefCell::default(),
        };
        let Some(first) = self.days.first() else {
            return out;
        };
        let mut filter = GodinFilter::new(3600.0 / f64::from(first.step_s));
        let cols = self.elements * first.layers as usize;
        let total: usize = self.days.iter().map(|d| d.steps as usize).sum();
        let mut x = vec![0.0; total];
        for (k, field) in first.fields.iter().enumerate() {
            if self
                .days
                .iter()
                .any(|d| d.fields.get(k).is_none_or(|f| f.name != field.name))
            {
                continue; // days that do not line up are left as they are
            }
            for c in 0..cols {
                let mut s = 0;
                for d in &self.days {
                    for i in 0..d.steps as usize {
                        x[s] = f64::from(d.fields[k].values[i * cols + c]);
                        s += 1;
                    }
                }
                if x.iter().any(|v| !v.is_finite()) {
                    continue;
                }
                let m = filter.apply(&x);
                let mut s = 0;
                for d in &mut out.days {
                    for i in 0..d.steps as usize {
                        #[allow(clippy::cast_possible_truncation)]
                        let v = m[s] as f32;
                        d.fields[k].values[i * cols + c] = v;
                        s += 1;
                    }
                }
            }
        }
        out
    }

    /// Whether the days hold a field of this name.
    pub(crate) fn has(&self, name: &str) -> bool {
        self.days.first().is_some_and(|d| d.field(name).is_some())
    }

    /// Does this field belong to the day at the requested time? Earlier
    /// files in the cache can have a different set of optional fields.
    pub(crate) fn has_at(&self, t: f64, name: &str) -> bool {
        self.locate(t)
            .is_some_and(|(d, _, _)| self.days[d].field(name).is_some())
    }

    /// Stop a move at the first change between supported and unsupported
    /// time, in either direction. Adjacent files are one continuous span.
    /// A boundary at the start itself must never make a zero-length step.
    pub(crate) fn stop_at_gap(&self, from: f64, to: f64) -> f64 {
        let lo = from.min(to);
        let hi = from.max(to);
        let mut stop = to;
        let mut consider = |edge: f64| {
            if lo < edge && edge < hi {
                stop = if from < to {
                    stop.min(edge)
                } else {
                    stop.max(edge)
                };
            }
        };
        let first = self
            .days
            .partition_point(|day| day.t0 as f64 <= lo)
            .saturating_sub(1);
        for d in first..self.days.len() {
            let day = &self.days[d];
            let start = day.t0 as f64;
            if start >= hi {
                break;
            }
            if d == 0 {
                consider(start);
            }
            let step = f64::from(day.step_s);
            let last = start + f64::from(day.steps.saturating_sub(1)) * step;
            if last >= hi {
                break;
            }
            if let Some(next) = self.days.get(d + 1) {
                let next_start = next.t0 as f64;
                if next_start.to_bits() == (last + step).to_bits() {
                    continue;
                }
                consider(next_start);
            }
            consider(last);
        }
        stop
    }

    /// At a stored time only the current row is needed. A missing field or
    /// NaN in a later row must not hide that sample, even at zero weight.
    /// The legacy clock also returns a zero fraction when holding the last
    /// value in a gap. Keep both lookups there to preserve its coverage rules.
    fn field_position(&self, t: f64) -> Option<(usize, usize, Option<f64>)> {
        let (d, i, f) = self.locate(t)?;
        let day = &self.days[d];
        // Only the stored timestamp qualifies. Near it we need both rows.
        #[allow(clippy::float_cmp)]
        let exact = f == 0.0 && t == day.t0 as f64 + i as f64 * f64::from(day.step_s);
        Some((d, i, (!exact).then_some(f)))
    }

    /// One element's value of a field at `t`, as `at` gives it.
    pub(crate) fn value(&self, t: f64, name: &str, e: usize) -> Option<f64> {
        let (d, i, fraction) = self.field_position(t)?;
        let a = f64::from(*self.row(d, i, name)?.get(e)?);
        let Some(f) = fraction else {
            return Some(a);
        };
        let b = f64::from(*self.row(d, i + 1, name)?.get(e)?);
        Some(a * (1.0 - f) + b * f)
    }

    /// Several fields at a triangle's nodes, with one time lookup and one row
    /// pair lookup per field. The interpolation arithmetic matches `value`.
    pub(crate) fn values_at_nodes<const F: usize>(
        &self,
        t: f64,
        names: [&str; F],
        nodes: [usize; 3],
    ) -> Option<[[f64; 3]; F]> {
        let (d, i, fraction) = self.field_position(t)?;
        let mut values = [[0.0; 3]; F];
        for (field, name) in names.into_iter().enumerate() {
            let a = self.row(d, i, name)?;
            let next = if let Some(f) = fraction {
                Some((self.row(d, i + 1, name)?, f))
            } else {
                None
            };
            for (j, node) in nodes.into_iter().enumerate() {
                let x = f64::from(*a.get(node)?);
                values[field][j] = match next {
                    Some((b, f)) => x * (1.0 - f) + f64::from(*b.get(node)?) * f,
                    None => x,
                };
            }
        }
        Some(values)
    }

    /// The next interpolation knot strictly after `t`, including a new day's
    /// start. This does not invent field coverage across a missing interval.
    pub(crate) fn next_knot(&self, t: f64) -> Option<f64> {
        let (d, i, _) = self.locate(t)?;
        let day = &self.days[d];
        #[allow(clippy::cast_precision_loss)]
        let within = (i < day.steps as usize)
            .then(|| day.t0 as f64 + (i + 1) as f64 * f64::from(day.step_s));
        #[allow(clippy::cast_precision_loss)]
        let next_day = self.days.get(d + 1).map(|day| day.t0 as f64);
        within
            .into_iter()
            .chain(next_day)
            .filter(|&s| s > t)
            .min_by(f64::total_cmp)
    }

    /// Whether `t` has actual adjacent time knots rather than a legacy held
    /// value or interpolation across an absent day. Legacy callers are unchanged.
    pub(crate) fn covered(&self, t: f64) -> bool {
        let Some((d, i, f)) = self.locate(t) else {
            return false;
        };
        let day = &self.days[d];
        let left = day.t0 as f64 + i as f64 * f64::from(day.step_s);
        if (t - left - f * f64::from(day.step_s)).abs() > 1e-6 {
            return false;
        }
        f == 0.0
            || i + 1 < day.steps as usize
            || self.days.get(d + 1).is_some_and(|next| {
                i64::try_from(i + 1)
                    .ok()
                    .and_then(|index| index.checked_mul(i64::from(day.step_s)))
                    .and_then(|elapsed| day.t0.checked_add(elapsed))
                    == Some(next.t0)
            })
    }

    /// At an exact knot use the stored row alone. Between knots, a missing
    /// value at either endpoint stays missing. Absent fields return `None`.
    pub(crate) fn at(&self, t: f64, name: &str) -> Option<Vec<f64>> {
        let (d, i, fraction) = self.field_position(t)?;
        let a = self.row(d, i, name)?;
        let Some(f) = fraction else {
            return Some(a.iter().copied().map(f64::from).collect());
        };
        let b = self.row(d, i + 1, name)?;
        Some(
            a.iter()
                .zip(b)
                .map(|(x, y)| f64::from(*x) * (1.0 - f) + f64::from(*y) * f)
                .collect(),
        )
    }

    /// A compensated streamfunction with an interval-local quadratic bubble.
    /// All four fields use the same nodes and clock. Unlike ordinary legacy
    /// fields, this transport representation never bridges a missing interval.
    pub(crate) fn transport_at(&self, t: f64) -> Option<Vec<f64>> {
        let sample = self.transport_sample(t)?;
        Some((0..self.elements).map(|n| sample.value(n)).collect())
    }

    /// The same compensated, quadratic-in-time transport representation at
    /// only the requested nodes. Particle stages need no whole-mesh allocation.
    pub(crate) fn transport_at_nodes(&self, t: f64, nodes: [usize; 3]) -> Option<[f64; 3]> {
        let sample = self.transport_sample(t)?;
        Some(nodes.map(|n| sample.value(n)))
    }

    fn transport_sample(&self, t: f64) -> Option<TransportSample<'_>> {
        let (d, i, f) = self.locate(t)?;
        let day = &self.days[d];
        let left = day.t0 as f64 + i as f64 * f64::from(day.step_s);
        if (t - left - f * f64::from(day.step_s)).abs() > 1e-6 {
            return None;
        }
        let hi = self.row(d, i, "transport_psi_hi")?;
        let lo = self.row(d, i, "transport_psi_lo")?;
        if f == 0.0 {
            return Some(TransportSample::Knot { hi, lo });
        }
        if i + 1 == day.steps as usize {
            let next = self.days.get(d + 1)?;
            let next_time = i64::try_from(i + 1)
                .ok()?
                .checked_mul(i64::from(day.step_s))?
                .checked_add(day.t0)?;
            if next.t0 != next_time || next.step_s != day.step_s {
                return None;
            }
        }
        let end_hi = self.row(d, i + 1, "transport_psi_hi")?;
        let end_lo = self.row(d, i + 1, "transport_psi_lo")?;
        let bubble_hi = self.row(d, i, "transport_bubble_hi")?;
        let bubble_lo = self.row(d, i, "transport_bubble_lo")?;
        Some(TransportSample::Interval {
            hi,
            lo,
            end_hi,
            end_lo,
            bubble_hi,
            bubble_lo,
            fraction: f,
        })
    }

    /// Each element's mean of a field over every step of every day held,
    /// missing values (NaN) left out; NaN for an element with none.
    fn mean(&self, name: &str) -> Vec<f64> {
        let mut sum = vec![0.0; self.elements];
        let mut count = vec![0u32; self.elements];
        if self.elements == 0 {
            return sum;
        }
        for d in &self.days {
            let Some(f) = d.field(name) else {
                continue;
            };
            for row in f.values.chunks_exact(self.elements).take(d.steps as usize) {
                for ((s, k), &v) in sum.iter_mut().zip(&mut count).zip(row) {
                    if v.is_finite() {
                        *s += f64::from(v);
                        *k += 1;
                    }
                }
            }
        }
        sum.iter()
            .zip(&count)
            .map(|(s, &k)| if k > 0 { s / f64::from(k) } else { f64::NAN })
            .collect()
    }

    /// A field at `t` as `at` gives it; with `less_mean`, each element's
    /// value less its own mean over the days held (`mean`): water level
    /// "either side of mean level" (specification 8.4), the same at a place
    /// whichever particles are there.
    pub(crate) fn field_at(&self, t: f64, name: &str, less_mean: bool) -> Option<Vec<f64>> {
        let mut v = self.at(t, name)?;
        if less_mean {
            let mut means = self.means.borrow_mut();
            let m = means
                .entry(name.to_owned())
                .or_insert_with(|| self.mean(name));
            for (x, m) in v.iter_mut().zip(m.iter()) {
                *x -= m;
            }
        }
        Some(v)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use fdmr_format::{Encoding, Field};

    #[test]
    fn node_batches_are_bit_exact_at_knots_gaps_and_missing_values() {
        let mut s = Series::default();
        for t0 in [0, 120, 360] {
            s.insert(FieldFile {
                reach: "node-batch".into(),
                dims: 2,
                elements: 4,
                layers: 1,
                steps: 2,
                t0,
                step_s: 60,
                fields: ["u", "v", "level"]
                    .into_iter()
                    .map(|name| Field {
                        name: name.into(),
                        unit: "test".into(),
                        encoding: Encoding::F32,
                        values: vec![0.0, -0.0, 1.25, f32::NAN, 3.5, -8.25, 16.0, 4.5],
                    })
                    .collect(),
            });
        }
        let nodes = [3, 0, 2];
        for t in [
            -1.0, 0.0, 7.5, 60.0, 90.0, 120.0, 150.0, 240.0, 360.0, 420.0, 900.0,
        ] {
            let actual = s.values_at_nodes(t, ["u", "v", "level"], nodes);
            for (field, name) in ["u", "v", "level"].into_iter().enumerate() {
                for (j, node) in nodes.into_iter().enumerate() {
                    assert_eq!(
                        actual.map(|v| v[field][j].to_bits()),
                        s.value(t, name, node).map(f64::to_bits)
                    );
                }
            }
        }
        assert!(s.values_at_nodes(0.0, ["absent"], nodes).is_none());
        assert!(s.values_at_nodes(0.0, ["u"], [0, 1, 4]).is_none());
    }

    #[test]
    fn tidal_mean_filters_across_the_days_as_one_series() {
        // Two elements, five days of 15-minute steps, in five day files.
        let per_day = 96usize;
        let x = |i: usize, e: usize| {
            #[allow(clippy::cast_precision_loss)]
            let h = i as f64 / 4.0;
            #[allow(clippy::cast_precision_loss)]
            let base = 100.0 * (e + 1) as f64;
            base + 40.0 * (std::f64::consts::TAU * h / 12.4206).sin()
        };
        let mut s = Series::default();
        for d in 0..5 {
            let values: Vec<f32> = (0..per_day)
                .flat_map(|i| (0..2).map(move |e| x(d * per_day + i, e) as f32))
                .collect();
            let f = FieldFile {
                reach: "test".into(),
                dims: 1,
                elements: 2,
                layers: 1,
                steps: 96,
                t0: i64::try_from(d * 86_400).unwrap(),
                step_s: 900,
                fields: vec![Field {
                    name: "flow".into(),
                    unit: "m3/s".into(),
                    encoding: Encoding::F32,
                    values,
                }],
            };
            let mut b = Vec::new();
            f.write_to(&mut b).unwrap();
            s.load_day(&b, &["flow"], 2).unwrap();
        }
        let m = s.tidal_mean();
        for e in 0..2 {
            let whole: Vec<f64> = (0..5 * per_day)
                .map(|i| f64::from(x(i, e) as f32))
                .collect();
            let want = fdmr_math::signal::godin(&whole, 4.0);
            for i in [0, 150, 240, 300, 479] {
                let got = m.at(i as f64 * 900.0, "flow").unwrap()[e];
                assert!(
                    (got - want[i]).abs() < 1e-3,
                    "e {e} i {i}: {got} vs {}",
                    want[i]
                );
            }
        }
        // The middle day has the tide gone.
        let mid = m.at(2.5 * 86_400.0, "flow").unwrap();
        assert!(
            (mid[0] - 100.0).abs() < 0.5 && (mid[1] - 200.0).abs() < 0.5,
            "{mid:?}"
        );
        // A field the days do not hold is missing, not a panic (a layer
        // asking a reach for a field it does not publish).
        assert!(m.at(2.5 * 86_400.0, "ssc").is_none());
    }

    #[test]
    fn forgetting_lets_go_of_the_days_ended_and_keeps_the_rest() {
        // Three days of two hourly steps, each element at its day's number.
        let mut s = Series::default();
        for d in 0..3i64 {
            let f = FieldFile {
                reach: "test".into(),
                dims: 1,
                elements: 1,
                layers: 1,
                steps: 2,
                t0: d * 7200,
                step_s: 3600,
                fields: vec![Field {
                    name: "level".into(),
                    unit: "m".into(),
                    encoding: Encoding::F32,
                    #[allow(clippy::cast_precision_loss)]
                    values: vec![d as f32; 2],
                }],
            };
            let mut b = Vec::new();
            f.write_to(&mut b).unwrap();
            s.load_day(&b, &[], 1).unwrap();
        }
        // The mean over the three days, kept until a day goes.
        assert_eq!(s.field_at(9000.0, "level", true).unwrap(), vec![0.0]);
        // A day still running at t stays: nothing goes.
        assert!(!s.forget_before(7199.0));
        assert_eq!(s.start(), Some(0.0));
        // The first day ends at 7200 s: it goes, the second and third stay.
        assert!(s.forget_before(7200.0));
        assert_eq!(s.start(), Some(7200.0));
        assert_eq!(s.at(9000.0, "level").unwrap(), vec![1.0]);
        // The mean is over the days held now.
        assert_eq!(s.field_at(9000.0, "level", true).unwrap(), vec![-0.5]);
        // Before the first day held, nothing.
        assert!(s.at(3600.0, "level").is_none());
        assert!(s.forget_before(1e9));
        assert!(s.is_empty());
    }

    #[test]
    fn level_less_mean_is_each_elements_own_over_the_days_held() {
        // Two elements over two days of two steps: element 0 at 1, 2 then 3, 4
        // (mean 2.5); element 1 at 10 with one step missing (mean 10).
        let mut s = Series::default();
        for (d, values) in [
            (0i64, vec![1.0f32, 10.0, 2.0, f32::NAN]),
            (1, vec![3.0, 10.0, 4.0, 10.0]),
        ] {
            let f = FieldFile {
                reach: "test".into(),
                dims: 1,
                elements: 2,
                layers: 1,
                steps: 2,
                t0: d * 7200,
                step_s: 3600,
                fields: vec![Field {
                    name: "level".into(),
                    unit: "m".into(),
                    encoding: Encoding::F32,
                    values,
                }],
            };
            let mut b = Vec::new();
            f.write_to(&mut b).unwrap();
            s.load_day(&b, &[], 2).unwrap();
        }
        let got = s.field_at(7200.0, "level", true).unwrap();
        assert!(
            (got[0] - 0.5).abs() < 1e-9 && got[1].abs() < 1e-9,
            "{got:?}"
        );
        assert_eq!(s.field_at(7200.0, "level", false).unwrap(), vec![3.0, 10.0]);
        assert!(s.field_at(7200.0, "ssc", true).is_none());
    }

    fn sample_days() -> Series {
        let mut s = Series::default();
        for (t0, name, data) in [
            (0, "temperature", vec![8.0, 2.0, 4.0, f32::NAN, 4.0, 6.0]),
            (120, "ssc", vec![7.0, 10.0, f32::NAN, 3.0, 16.0, 8.0]),
            (240, "ec", vec![200.0; 6]),
            (480, "ssc", vec![4.0; 6]),
        ] {
            let f = FieldFile {
                reach: "sample".into(),
                dims: 1,
                elements: 3,
                layers: 1,
                steps: 2,
                t0,
                step_s: 60,
                fields: vec![
                    Field {
                        name: name.into(),
                        unit: "test".into(),
                        encoding: Encoding::F32,
                        values: data,
                    },
                    Field {
                        name: "area".into(),
                        unit: "m2".into(),
                        encoding: Encoding::F32,
                        values: if t0 == 0 { vec![1.0; 6] } else { vec![3.0; 6] },
                    },
                ],
            };
            let mut bytes = Vec::new();
            f.write_to(&mut bytes).unwrap();
            s.load_day(&bytes, &[], 3).unwrap();
        }
        s
    }

    #[test]
    fn exact_sample_single_element() {
        let s = sample_days();
        assert_eq!(s.value(0.0, "temperature", 0), Some(8.0));
        assert_eq!(s.value(180.0, "ssc", 1), Some(16.0));
        assert_eq!(s.value(300.0, "ec", 1), Some(200.0));
    }

    #[test]
    fn exact_sample_whole_field() {
        let s = sample_days();
        assert_eq!(s.at(0.0, "temperature").unwrap(), [8.0, 2.0, 4.0]);
        assert_eq!(
            s.field_at(0.0, "temperature", true).unwrap(),
            [0.0, -1.0, -1.0]
        );
        assert_eq!(s.at(180.0, "ssc").unwrap(), [3.0, 16.0, 8.0]);
    }

    #[test]
    fn exact_sample_triangle() {
        let s = sample_days();
        assert_eq!(
            s.values_at_nodes(0.0, ["area", "temperature"], [2, 1, 0]),
            Some([[1.0; 3], [4.0, 2.0, 8.0]])
        );
        assert_eq!(
            s.values_at_nodes(180.0, ["ssc"], [0, 1, 2]),
            Some([[3.0, 16.0, 8.0]])
        );
    }

    #[test]
    fn exact_sample_missing_field_at_midnight() {
        let s = sample_days();
        assert_eq!(s.at(180.0, "ssc"), Some(vec![3.0, 16.0, 8.0]));
        assert_eq!(s.at(300.0, "ec"), Some(vec![200.0; 3]));
        assert!(s.at(60.0, "temperature").unwrap()[0].is_nan());
    }

    #[test]
    fn exact_sample_controls_keep_missing_values_and_interpolation() {
        let s = sample_days();
        assert!(s.value(120.0, "ssc", 2).unwrap().is_nan());
        for t in [1.0e-8, 30.0, 59.999_999] {
            assert!(s.at(t, "temperature").unwrap()[0].is_nan());
            assert!(s.value(t, "temperature", 0).unwrap().is_nan());
            assert!(s.values_at_nodes(t, ["temperature"], [1, 2, 0]).unwrap()[0][2].is_nan());
        }
        assert_eq!(s.value(30.0, "temperature", 1), Some(3.0));
        assert_eq!(s.at(90.0, "area").unwrap(), [2.0; 3]);
        assert_eq!(
            s.values_at_nodes(90.0, ["area"], [0, 1, 2]),
            Some([[2.0; 3]])
        );
        assert!(s.at(180.000_001, "ssc").is_none());
        assert!(s.at(360.0, "ec").is_none());
        assert!(!s.covered(360.0));
        assert!(s.at(-1.0, "temperature").is_none());
        assert!(s.value(0.0, "temperature", 3).is_none());
        assert!(s.values_at_nodes(0.0, ["temperature"], [0, 1, 3]).is_none());
    }
}
