# How does the same set of forecasts age over two weeks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/complete-fortnight-20261227.html) · Forecast verification · 2026-12-27 · completed

Seven Delta issue dates had all 14 days at 23 conductivity, two salinity and five flow gauges.

## Question

Can we follow forecasts that had a full 14 days to verify and show the historical spread of their errors?

## Method

Use only issues published at least 14 days before the cutoff and inside the 30-day window. Keep the earliest eligible issue per UTC date at each physical station before requiring all 14 days. Use verified future observations only.

## Measured

Daily station error, signed 10th and 90th percentiles and comparison on shared issues. Count observed days separately from stated forecast reach.

## Results

Seven Delta issue dates had all 14 days at 23 conductivity, two salinity and five flow gauges.

Typical Delta conductivity error rose from 38.95 to 134.77 µS/cm from day 1 to day 14. DSM2 scored 37.06 and 128.74. Sturgeon was closer at 10 of 23 and 7 of 23 respectively.

Typical flow error on the Willamette rose from 52.63 to 1,017.42 m³/s. The Rhine and Meuse branches rose from 29.47 to 117.96. The Passaic rose from 2.13 to 122.94. The Green rose from 11.71 to 19.43. These are different rivers with very different discharges.

All 1,512 complete station-day comparison rows reproduce from the issue counts and squared errors. Five regions support this comparison, with 39 measured series.

## Physics

No change to the physics.

## Prediction

The evidence is about past forecasts. Changes made since those issues have not earned a new two-week score.

## Decision

Publish the same-start daily comparison, historical error ranges and missing measurements. No model selection follows from a ranking alone.

## Limitations

Overlapping observations and issue dates do not constitute independent events.

Only two dates qualify on the Green and four on the Passaic. No percentile range is shown there. A reading during day 14 need not be exactly 336 hours ahead.

## Reproduction

Run python -I tools/validation/forecast_horizons/report.py --check in the model repository. The attached instructions describe the separate read-only extraction. It depends on the operational observations and forecasts at this cutoff.

## Record history

- 2026-12-27 · 27 December 2026. Added after the first coverage count and before evaluating complete two-week cohorts.
- 2026-12-27 · Verification completed on 27 December 2026 UTC. Publish the same-start daily comparison, historical error ranges and missing measurements. No model selection follows from a ranking alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/complete-fortnight-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/complete-fortnight-20261227.json)
