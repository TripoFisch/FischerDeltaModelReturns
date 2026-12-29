# Can the upper-river improvements survive a new measurement archive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-challenge-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Temperature error fell against both holds across both rivers and both years. Discharge improved only modestly overall.

## Question

In 2023 the most promising temperature method used fourteen days' worth of change variance to temper seasonal relaxation. The best flow estimate averaged a persistent observed balance with the previous channel response. Both failed some development panels.

## Method

Lock fortnight as the primary water method and local_average as the primary flow model. Follow the registered 2023 scoring code unchanged in 2024 and 2026. Also identify the Gaussian outlet with neutral missing-flow fallback and empirical seven-day skill (season_safe and seven) for temperature, and the original channel and storage-residual methods (channel and departure) for flow, as secondary only. Report every other development candidate as exploratory. Freeze 2021–22 fits, the 2023 controls and all executable inputs before fetching the new CDEC station values. Do not tune to a held result.

## Measured

Use the unchanged measurements, three controls and every check from the 2023 development plan. Record the candidate, training years, input identities and script hashes before first retrieval of these challenge targets. Replay both new years without recalibration, selection or altered gates. Keep every exploratory alternative visible. No promotion from a secondary result or from averages that fail any year, river, season, day-14, station, offset or timing protection. Do not represent this as a fully independent weather record, as the same GEFS fields were already tested elsewhere. Identical days for each comparison, at least 18 valid measurements in each daily mean, issue at 08 UTC on each of the 22 May 26 to June 16 and 142 July 1 to November 19 dates in the designated year. Score absolute and root mean squared errors against measurements. Require lower overall and second-week MAE and RMSE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse in any river or season against all primary controls. No deterioration under a 0.3°C temperature offset or a 5% flow offset. Retain all reported measurements inside physical limits. Missing data and event days remain visible. Do not replace a model on exploratory evidence. Primary controls are the last raw reading no more than two hours old, the latest measured daily mean, and an annual plus semiannual normal from the two fitting periods with the local daily anomaly relaxed by its clipped lag-one coefficient. Require the latest daily mean with at least 18 readings. Stress the launch histories, leave targets and fits unchanged and apply the same rules to the altered controls. Fit only on measured 2021–22 warm seasons. Use 2024 and 2026 once as new station comparisons.

## Results

Across 34,977 station-days the locked temperature forecast scored 0.637°C RMSE versus 0.811°C for the last reading and 0.762°C for the previous daily mean. Day fourteen gave 0.718°C against 0.973°C and 0.935°C over 2,480 pairs.

Over 17,879 discharge comparisons, RMSE fell from 47.35 to 46.83 m³/s versus the last reading. Day fourteen fell from 59.76 to 57.79 m³/s over 1,276 cases. The trial was slightly worse in 2024 overall. Only 3 of 8 temperature and 1 of 8 flow panels passed every nominal protection.

## Physics

A stable cold release and a changing heat gain downstream need different responses. Abrupt lateral runoff remains inadequately represented.

## Prediction

The point improvement persists in the new station comparisons. Both methods still fail required local or seasonal checks.

## Decision

Keep the two locked methods in research. Do not substitute a secondary or change live settings.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Sealed the complete inputs, methods and 2023 scores at 2026-12-29T01:27:18.995294+00:00 before first retrieving the other two station calendars.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-challenge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-challenge-20261229.json)
