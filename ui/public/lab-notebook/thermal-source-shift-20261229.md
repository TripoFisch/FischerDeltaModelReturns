# Can the source recognize a season outside the early training envelope?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-shift-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

A smoothly declining weight improved the broad thermal average. No temperature or flow variant met all checks in any panel.

## Question

A regulated release often changes less than the full seasonal expectation, especially when the two earlier years do not span the current state.

## Method

For each gauge derive a continuous weight between the last daily measurement and the harmonic seasonal forecast from the current departure divided by the two-year root mean square departure for that gauge. Test an inverse quadratic weight, a Gaussian weight and a compact-support weight of one minus squared normalized departure clipped to zero. Apply the same deterministic rule separately to temperature and streamflow, without location-specific switches.

## Measured

Identical days for each comparison, at least 18 valid measurements in each daily mean, issue at 08 UTC on each of the 22 May 26 to June 16 and 142 July 1 to November 19 dates in the designated year. Score absolute and root mean squared errors against measurements. Require lower overall and second-week MAE and RMSE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse in any river or season against all primary controls. No deterioration under a 0.3°C temperature offset or a 5% flow offset. Retain all reported measurements inside physical limits. Missing data and event days remain visible. Do not replace a model on exploratory evidence. Primary controls are the last raw reading no more than two hours old, the latest measured daily mean, and an annual plus semiannual normal from the two fitting periods with the local daily anomaly relaxed by its clipped lag-one coefficient. Require the latest daily mean with at least 18 readings. Stress the launch histories, leave targets and fits unchanged and apply the same rules to the altered controls. Fit only on measured 2021–22 warm seasons. Use the matched 2023 calendars only at this step.

## Results

For temperature in °C, pooled RMSE on 17,835 days was 0.908 (quadratic), 0.899 (gaussian), 0.926 (finite). Holding the last reading gave 1.013 and holding the last day gave 0.971.

For flow in m³/s, pooled RMSE on 8,430 days was 35.269 (quadratic), 35.470 (gaussian), 35.790 (finite). Holding the last reading gave 34.657 and holding the last day gave 35.592.

## Physics

The dry training periods provide little evidence for the response of a reservoir carrying much more water.

## Prediction

The thermal and flow criteria apply separately. Neither result passed every development check.

## Decision

Retain this result in the comparison, without changing the forecasting model.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-shift-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-shift-20261229.json)
