# Can a changing regime be identified before launch using older issue errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-adapt-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

The seven-day version was a secondary candidate for the held thermal test. No thermal variant met a whole panel, while each flow variant passed one.

## Question

A highly regulated dam can hold a nearly constant temperature for weeks and change quickly later. Its recent departures may contain signals that distinguish these periods.

## Method

At each source use only the 14 days through launch to compare the two existing water-only predictions at lag one, three and seven days. Generate each earlier seasonal prediction using that historical start, and compare both methods on the same earlier targets. Weight the new seasonal prediction by the preceding hold squared error divided by the sum of hold and seasonal squared errors. Require five matched days. Use a daily mean if there is no support. Propagate the same release-level change downstream as in the variability study.

## Measured

Identical days for each comparison, at least 18 valid measurements in each daily mean, issue at 08 UTC on each of the 22 May 26 to June 16 and 142 July 1 to November 19 dates in the designated year. Score absolute and root mean squared errors against measurements. Require lower overall and second-week MAE and RMSE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse in any river or season against all primary controls. No deterioration under a 0.3°C temperature offset or a 5% flow offset. Retain all reported measurements inside physical limits. Missing data and event days remain visible. Do not replace a model on exploratory evidence. Primary controls are the last raw reading no more than two hours old, the latest measured daily mean, and an annual plus semiannual normal from the two fitting periods with the local daily anomaly relaxed by its clipped lag-one coefficient. Require the latest daily mean with at least 18 readings. Stress the launch histories, leave targets and fits unchanged and apply the same rules to the altered controls. Fit only on measured 2021–22 warm seasons. Use the matched 2023 calendars only at this step.

## Results

For temperature in °C, pooled RMSE on 17,835 days was 0.926 (one), 0.902 (three), 0.893 (seven). Holding the last reading gave 1.013 and holding the last day gave 0.971.

For flow in m³/s, pooled RMSE on 8,430 days was 34.351 (one), 34.462 (three), 34.523 (seven). Holding the last reading gave 34.657 and holding the last day gave 35.592.

## Physics

Recent forecast disagreements can reflect a persistent release shift, with too few dates to establish whether it will last.

## Prediction

The thermal and flow criteria apply separately. Neither result passed every development check.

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

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-adapt-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-adapt-20261229.json)
