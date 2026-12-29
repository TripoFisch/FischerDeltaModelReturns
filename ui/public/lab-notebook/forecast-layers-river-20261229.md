# Can the river background follow a receding flood?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-river-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The closing 25 hours helped explain the winter miss but carrying the same correction into summer hurt current forecasts.

## Question

The remaining January current errors are biased toward ebb at all three locations. Can a prelaunch residual measure a change in background freshwater flow?

## Method

Subtract the estimated local compound tide from the first fortnight of measured current. Compare a constant residual equal to the last 25-hour average, an exponentially relaxing residual with a three-day time, and a background linear drift estimated across the fortnight and saturating with a seven-day time after launch. Use the same rules for salt differences. Preserve signed anomalies without tuning.

As an independent alternative, fit the local compound regression together with a background linear trend, with slope tapering after launch over seven days. Also keep the last estimated trend level fixed for the future. Use the prior compound prediction for a missing trailing block under half coverage. Preserve the depth contrast of the original current for background-only arms.

## Measured

Inspect current errors, directional reversal timing and signed bias for both winter and summer, and secondary signed conductivity differences. Require improvement over the compound predictor at all supported current sites without date selection.

## Results

At Bay Point January current RMS fell from 16.66 to 15.76 cm/s with the last residual held and to 15.32 with the jointly fitted final trend level held. August 2022 worsened from 17.55 to 18.08 and 18.15.

A continuously extrapolated residual with a saturating time scale increased average current error from 13.35 to 13.70 cm/s. Holding the last residual reduced it to 13.16.

For the four adequate conductivity differences the flat correction lowered mean RMS from 1,437 to 1,232 µS/cm. January at Bay Point improved from 2,381 to 1,672, while August 2022 worsened from 1,161 to 1,185.

## Physics

A receding input could bias the preceding fortnight. A short residual also absorbs errors in phase and weather. No independent discharge observations enter this test.

## Prediction

A single background extrapolator does not transfer cleanly across conditions.

## Decision

Keep the correction as a competing explanation. Check agreement between short and long residuals before moving the baseline.

## Limitations

The residual also contains tide and meteorology. These historical tests do not identify the source of the running mean change.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the correction as a competing explanation. Check agreement between short and long residuals before moving the baseline.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-river-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-river-20261229.json)
