# Is the lowest elevation in the Tom Paine model actually the bed?

Registered December 29 2026 after the [first sounding windows](tp-bathy-check.json).
The extracted virtual section in upper Tom Paine begins near −10 ft.
The low end of measured bed transects is much shallower. A numerical
slot or common low grid entry may have little wetted width. Do not
apply the elevation difference as a correction before testing this.
This is a focused physical cross-section audit. No time-series score,
protected period, operation or geometry change.

## Independent support

Use the existing two identical sets of 185–194 virtual sections and
the independent 2021–22 survey windows, whose attributes and geometry
agree vertically. Explicitly retain the discrepancy between one field
class label and the survey dates. Do not use the older 2018 measurements
for an absolute bed because shape Z and attribute Z disagree.
Check all supported native and reduced centerline transects defined
in [the first sampling plan](tp-depth-sampling.md), separately.
Treat the projection along the model line as an estimate.

Project each valid 10 m station band onto its channel normal at the
center. Reject duplicate, unsupported or out-of-axis profiles. Compare
10th percentile and minimum sounding with the model elevation at
first nonzero width and at widths 1 ft, 5 ft, 10 ft and 25% of
the registered reference width. Quantify the model area below the
surveyed low point and the fraction of wetted area this contributes
at +2 ft. When evaluating the model shape linearly interpolate
the neighboring virtual-section metrics at the corresponding chainage.

## Area and conveyance

Treat each supported cross section as a broken line through the
soundings. Average elevations within a 0.1 m horizontal bin.
For direct area comparisons require an endpoint on each side above
the surface, at least four observations, largest interior gap ≤4 m
and a profile angle within 30 degrees of the normal. Report where
these requirements fail without fabricating banks. Test the same
water surfaces of −0.5, 0, 1, 1.3, 2, 2.2, 3 and 5 ft NAVD88.
Compare area, top width, wetted perimeter and A(A/P)^(2/3)
with the archived section at each station. Keep n out of this
comparison. Where either geometry is dry show that state explicitly.
Repeat with the reduced centerline. Measure sensitivity of the
area conclusion to ±0.10 ft in the survey elevations.

A reach-wide revision would require at least three independent
locations with surveyed end coverage, consistent signs across
centerlines and stage uncertainty, and distinct apparent errors
above 10% at both 2 and 3 ft. The deepest coordinate alone is
insufficient. Do not extrapolate to missing stations, infer
a live diversion level, or substitute corrected geometry into
a released model. Record uncertainty even if all checks fail.
