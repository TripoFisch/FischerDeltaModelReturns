# Does a ratio of optical readings predict the other bottle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-proportions-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

One measured bottle and two optical readings recovered the second Benicia concentration much better than using the first bottle alone. The same method failed at Mallard.

## Question

Can a single height's measured concentration and the two turbidity signals reconstruct the other height without a local calibration?

## Method

Test both directions and several timing conventions on the supported historical Benicia and Mallard sample pairs.

## Measured

Report absolute and squared concentration errors, logarithmic errors, depth bias, perturbations, seasons and sensitivity to each individual visit.

## Results

Reversing the calculation to estimate the upper bottle gave 32.92 mg/L at Benicia and 97.85 at Mallard. Using the geometric mean of both simultaneous ratios gave 26.27 and 91.62 respectively.

On Benicia's supported visits the primary result passed both seasonal and single-omission tests in both directions. At Mallard removing the largest baseline error changed the lower reconstruction to 21.11 mg/L against 20.87 without correction. The spectacular failure is sensitive to one extreme, but the omission still does not show a benefit.

The lower reconstructions using both simultaneous ratios were closer on 30 of 32 Benicia visits and only five of 20 Mallard visits. No measurement was removed from the main comparison.

## Physics

Two measurements at different heights can track a real gradient but also respond to different particle sizes, timing or mounting. The test preserves each instrument's own units and uses only a dimensionless optical ratio.

## Prediction

At Benicia the lower-bottle root mean square error fell from 53.18 to 35.74 mg/L when the optical signal was taken at the two sample times, with 29 wins in 32 visits. At Mallard the error rose from 90.64 to 200.20, with seven wins in 20.

## Decision

Reject a common depth conversion across sites. Test declining the correction when neither instrument resolves a difference.

## Limitations

Archived boundary and flow records can include later revisions. Optical estimates are indirect. Three reused development windows do not establish live forecast accuracy.

One laboratory concentration is supplied for the same visit. These large errors describe reconstructing the other sample, separate from any forecast error.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 16:11 UTC.
- 2026-12-30 · Closed at 16:24 UTC. Reject a common depth conversion across sites. Test declining the correction when neither instrument resolves a difference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-proportions-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-proportions-20261230.json)
