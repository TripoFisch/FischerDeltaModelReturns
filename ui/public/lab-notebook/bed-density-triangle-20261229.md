# Can three stations separate channel pressure from pressure across the channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-triangle-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Adjacent stations reduced the error at every adequately sampled site-month. Using three gauges to estimate a flat salt field gave implausible winter directions.

## Question

Does resolving a two-dimensional salt field around the bend recover more of the near-bed current than the original Martinez–Mallard gradient?

## Method

Retain the three adjacent lower-sensor series, sites and masks from the local study. Reconstruct a uniform horizontal gradient by solving both lower-sensor chord equations on the same timestamp. Project onto each velocity axis and stress-test with the independent principal axis. Report matrix conditioning and sign reversals under the eight ±5% station offsets. No clipping of contrary gradients.

Compare to Martinez–Mallard 25-hour average over 30 km using the same retrospectively measured CDEC forcing, flags, units, hashes and clocks as layer-motion-head. Conventional controls are bed friction alone, local chord projection and unprojected lower difference. Use the seaward adjacent pair at CM31, sole adjacent pair elsewhere. Also test unprojected instantaneous instead of trailing conductivity. Score only synchronized complete rows, reset all arms at gaps. Test each fortnight for 80% coverage. Keep a separate pair-only test without requiring the third sensor.

## Measured

Measure RMS error and mean bottom-minus-mean flow near slack. A replacement must improve over the actual regional forcing on every eligible second half. Publish all partial or unfavorable cases. Check the inversion in a synthetic plane and with axes reversed.

## Results

On the same 6,315 second-half quarter hours, mean RMS error across five supported records was 5.349 cm/s with the original Martinez–Mallard forcing, 5.309 with a projected local contrast and 5.286 without projection. The local contrasts improved three and five records respectively.

The three-station geometry had condition number 6.07. All three fully supported comparisons improved over the regional control, 5.468 to 5.404 cm/s. None had a complete winter record.

In the partial winter data the plane reversed the inferred sign at CM31 on 1,082 of 1,433 available steps and at Toland on 1,391 of 1,433. A total of 500 and 1,110 respectively stayed reversed under all eight calibration scenarios.

## Physics

Three stations exactly determine a plane. The field can point the wrong way across a bend even where the observed salinity decreases inland on both chords.

## Prediction

The ordinary local difference is a stronger candidate for transfer. The winter sign problem makes the planar fit unreliable.

## Decision

Do not use the plane for pressure forcing. Carry the adjacent contrast into the reversal and mixing tests.

## Limitations

A three-point plane estimates two components only if the water between branches shares one field. It has no remaining spatial degrees of freedom. Poor conditioning or sign changes under plausible error are evidence against use.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not use the plane for pressure forcing. Carry the adjacent contrast into the reversal and mixing tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-triangle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-triangle-20261229.json)
