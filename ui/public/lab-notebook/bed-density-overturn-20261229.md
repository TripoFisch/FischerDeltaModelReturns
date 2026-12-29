# Does the direction of salt transport change the mixing length?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-overturn-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Restricting vertical mixing only when transport puts saltier water underneath fresher water cut Bay Point velocity error by 12%. Flood timing improved and ebb was essentially unchanged.

## Question

A shorter stirring length improves velocity but makes ebb timing worse. Does allowing destabilizing tidal straining to restore mixing help?

## Method

Use the previous instantaneous pressure, buoyancy frequency, bed drag, and signed preceding simulated half-shear. Preregister two opposing hypotheses. Limit the mixing length only when the simulated shear advects salt into a stable arrangement, or only during the opposite tendency as a negative control. The selector is the product of simulated shear and the seaward gradient, independent of the flood or ebb label. Confirm zero stratification reproduces the original momentum equation.

As a separate hypothesis, combine the measured growing-jump criterion with the mixing length cap. Also subtract the worst-case opposing 5% calibration offsets from the simulated straining version. Use the same supported named instruments as the last experiment. Check 25-hour and instantaneous gradients, the same regional comparator and both error directions on one common support.

## Measured

Require each eligible second half to improve RMS and both directional common-event errors without dropping matches relative to neutral instantaneous forcing. A larger count of opposing samples does not establish coincident success. Report true and false opposing quarter-hours. This is an exploratory check after seeing the previous cases.

## Results

For the three supported CM24 second halves, the ordinary instantaneous local calculation averaged 5.730 cm/s RMS error. The signed rule gave 5.042. Reversing the switch gave 6.109. The signed version also reduced first-half RMS error in each month.

Across 152 flood and 154 ebb turns, all matched, the signed rule reduced flood error from 10.08 to 6.73 minutes. Ebb changed from 6.405 to 6.385. One month was equal to numerical precision. This falls short of convincing improvement in both directions.

Correct opposing quarter hours rose from 12 to 52 out of 144, with no false detections. There were still 92 misses. The 5% offset sensitivity found 46 correct with no false detections. The signed 25-hour alternative found 46 with one false detection.

The remaining two Toland cases failed the coverage test. All three supported cases come from Bay Point. Sensor spacing, observed mean current and repeated use of these months limit transfer.

## Physics

Use inland-positive half-shear and a seaward minus inland lower conductivity slope. Only if previous simulated half-shear times the current slope is positive and the measured lower water is denser, multiply ordinary mixing by min(1, lagged friction speed divided by 0.1 times sampled thickness times buoyancy frequency).

## Prediction

The velocity and flood signal warrants a prospective test with simulated salt. Ebb differences are too small to resolve and most opposed intervals remain missing.

## Decision

Preserve the exact sign rule as an experimental candidate. Require prognostic vertical salt, independent windows and conservation checks before promotion.

## Limitations

Current straining can oppose an existing density gradient even if layering persists. Conditional mixing is an extreme sensitivity, not a validated rule. No testing outside the allowed calendar.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the exact sign rule as an experimental candidate. Require prognostic vertical salt, independent windows and conservation checks before promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-overturn-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-overturn-20261229.json)
