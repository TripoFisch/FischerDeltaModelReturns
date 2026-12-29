# Does the discharge balance hold between moving tide snapshots?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/crossclock-volume-20261229.html) · Travel across a moving tidal interface · 2026-12-29 · completed

Interpolating discharge preserved the budget between all tested frames. Blending velocity and depth separately did not.

## Question

When depth and speed vary simultaneously, can a time blend preserve the channel budget throughout an interval?

## Method

Retain every archived velocity, depth, contact and signed discharge snapshot. Compare each true interval at quarter, half and three-quarter time against a target linear in discharge. Compare endpoint velocity held fixed, linear velocity and linear discharge using the edge-mean water depth for each face. For a second independent alternative interpolate momenta at each vertex and divide by current vertex depth before forming the edge mean. Verify midpoint error against the exact speed and depth cross term. Integrate the error over each whole interval analytically for linear velocity and linearly changing depth.

At all 31 channel connections use the existing numerical discharge convention of edge-mean speed times edge-mean depth, summed across each contact. Keep the six experimental changes separate from the earlier 25 and report failed budgets, sign and annualised assumptions separately. If a crossing dries, flag its targets and avoid dividing by vanishing water. Do not assume continuity of a face-rate reconstruction inside the surrounding mesh.

## Measured

Report the earlier 0.0001 + 0.00001 times absolute target strict budget and 0.01 + 0.000002 times absolute target release budget, both in m³/s. Require target signs outside 10⁻⁶ m³/s and every release budget to pass. Retain flux maxima, integrated absolute and signed volume residuals and spacing. Transport weighting needs to recover the endpoint budgets to roundoff.

## Results

On 505 original-grid mixed intervals, the separate velocity blend missed the release check 7,664 times in 37,875 older channel comparisons and 2,882 times in 9,090 restored-opening tests. The held speed and vertex-weighted alternatives also missed.

A mean-section transport blend passed every release and strict budget at quarter, half and three-quarter time on all four scenarios. The largest velocity-blend error at the six new openings rose from 0.399 m³/s in the mixed 15-minute case to 29.45 m³/s in the four-hour stress case.

The exact depth-speed cross term contributed about 41,675 m³ of absolute discrepancy across the six new contacts in the 505-interval test.

## Physics

This is a product-of-averages interpolation error under a linearly varying target. Sections stayed wet. No annual scaling or measured flow comparison is warranted.

## Prediction

The result establishes consistency under a fixed target convention, with no evidence that a live forecast uses the tested interpolator.

## Decision

Retain transport blending as a numerical control and check the temporal variation hidden by sparse snapshots.

## Limitations

A linear target in discharge is a test of discrete consistency between snapshots. It does not establish the true discharge, pulse timing or performance of a particular live forecast interpolator.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain transport blending as a numerical control and check the temporal variation hidden by sparse snapshots.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/crossclock-volume-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/crossclock-volume-20261229.json)
