# Did wind or changes in sea level explain the missed current off Cape Henlopen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-setup-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Observed wind and sea-level changes helped explain the first day off Cape Henlopen, then hurt the full-period estimate.

## Question

A difference in daily average flow drove much of the turning model loss. Can observations from a nearby shore gauge identify a plausible forcing?

## Method

Request NOAA CO-OPS verified hourly water levels and hourly astronomical predictions with matched datum, and wind observations in metric units. Keep the original requests and input digests. Derive setup from measured minus predicted level, add its change over six hours and average wind stress proxies over the previous six hourly readings along and across the channel. Use wind direction as the direction the wind comes from. Predict the final training week with the 21-day signed current fit and regress paired current residuals on the setup pair, wind pair and their combination separately. Standardize each feature by the calibration week spread, use an intercept and ordinary least squares. Add the centered response only to the 28-day forecast. Diagnose the result with the actual later weather and setup separately, clearly labelled as hindsight. Also report their correlation with the common axial velocity error.

## Measured

Require at least 80% matched hourly support in calibration and testing, a better two-depth along-channel error at Cape Henlopen and across both groups, no loss above 5% and a lower error in the 25-hour moving average at the Cape. Try both sources separately even if the combined rule fails. Record missing products without substituting gauges. Hindsight can motivate a future archived-weather test only.

## Results

All 18 calibrations used the full 168 hours. At the Cape the signed current estimate missed the first day by 10.95 cm/s. Using later measured water-level anomalies reduced the miss to 7.10, wind alone to 10.33 and both to 6.81 cm/s.

Across 14 days the same control missed by 10.26 cm/s. The three diagnostic errors rose to 10.37, 10.54 and 10.66. Setup alone reduced the trailing 25-hour error from 4.71 to 4.10. Both together raised it to 4.84.

The Cape correlation of hourly mean residual current with the previous six-hour change in setup was 0.18. The correlation with the level anomaly itself was −0.03. Using both later measurements worsened the Delaware group from 10.01 to 10.31 and San Francisco from 8.55 to 8.81 cm/s.

## Physics

One shore station does not measure the pressure gradient across an entrance. The wind proxy also does not measure surface stress at an offshore meter.

## Prediction

The first-day improvement used later conditions. It was a diagnostic, and the 14-day criterion failed.

## Decision

Reject a fixed one-week response to these later measurements. A separate test would need multiple gauges and actual archived forecasts.

## Limitations

Use the four June 2012 San Francisco surveys SFB1205 through SFB1208 with NOAA station 9414290, and DEB2101 and DEB2102 with Lewes 8557380 for their own 2021 dates. Each earlier 28-day record supplies a 21-day fit and a seven-day calibration. Verify on the original 14-day window, solely as development. Public historical observations are final products, with no claim that they were issued at that time. Keep all data at UTC, shore winds separate from offshore currents and gauge predictions separate from measured sea level. No DSM2 counterpart or new holdout.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-setup-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-setup-20261229.json)
