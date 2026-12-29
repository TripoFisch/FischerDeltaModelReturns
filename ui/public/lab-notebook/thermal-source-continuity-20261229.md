# What happens when a reservoir gauge drops out?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-continuity-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

All three improved on their earlier missing-flow treatments. The Gaussian outlet fallback reduced pooled temperature error from 0.892 to 0.885°C.

## Question

Keswick had substantially fewer flow observations than temperature days in development. A release-dependent temperature forecast that falls back on a dry-year seasonal curve may introduce spurious heat during outages.

## Method

Re-run the storage-turnover, release conditioning and physical transport calculations with the current upstream daily level and unscaled air gradient when only release flow is missing. Revert to local daily persistence when the source thermometer is missing. Compare three variants using the full-volume turnover, the earlier Gaussian release candidate and the earlier direct storage-pressure ratio. No filling with later readings.

## Measured

Identical days for each comparison, at least 18 valid measurements in each daily mean, issue at 08 UTC on each of the 22 May 26 to June 16 and 142 July 1 to November 19 dates in the designated year. Score absolute and root mean squared errors against measurements. Require lower overall and second-week MAE and RMSE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse in any river or season against all primary controls. No deterioration under a 0.3°C temperature offset or a 5% flow offset. Retain all reported measurements inside physical limits. Missing data and event days remain visible. Do not replace a model on exploratory evidence. Primary controls are the last raw reading no more than two hours old, the latest measured daily mean, and an annual plus semiannual normal from the two fitting periods with the local daily anomaly relaxed by its clipped lag-one coefficient. Require the latest daily mean with at least 18 readings. Stress the launch histories, leave targets and fits unchanged and apply the same rules to the altered controls. Fit only on measured 2021–22 warm seasons. Use the matched 2023 calendars only at this step.

## Results

For temperature in °C, pooled RMSE on 17,835 days was 0.950 (volume_safe), 0.885 (season_safe), 0.909 (pressure_safe). Holding the last reading gave 1.013 and holding the last day gave 0.971.

Complete panels passed out of four were 1 (volume_safe), 1 (season_safe), 0 (pressure_safe).

## Physics

Losing a discharge observation does not imply losing the measured cold inlet. A neutral coefficient retains that information.

## Prediction

At least one river, season, lead or gauge failed a required comparison.

## Decision

Preserve the specified secondary comparison under the earlier lock. It cannot replace a failed primary.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-continuity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-continuity-20261229.json)
