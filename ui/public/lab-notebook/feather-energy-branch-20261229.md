# Can a shared analogue represent water above and below the Afterbay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-branch-20261229.html) · Feather heat · 2026-12-29 · completed

Using both branches to find past conditions could not keep the early-season gains.

## Question

A pulse from one branch may not describe the other. Can a historical pair improve the downstream response while preserving separate temperatures?

## Method

Use historical FOW and FRA trajectories from the same seven-day starting state. Test a common change, separate analogue increments, and an air-response blend applied at the outlet and Gridley. Preserve the current thermal gradient as a separate alternative. Restrict training to matched pre-2023 dates. Select by 2023 lower-reach RMSE. Compare across all four sites with the fixed earlier model, delayed temperature transfer and the latest daily mean. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

Among lower-reach alternatives a half blend won development at 1.264°C against 1.281°C for separate levels and 1.425°C for a common change.

With the earlier thermal forecast at the riffle the four-gauge comparison moved from 0.797 to 0.883°C in 2024 and from 1.010 to 0.999°C in 2026. Preserving the local thermal contrast gave 1.022 and 0.965°C.

## Physics

The two flow paths can have different temperatures, but their shared history does not reveal the actual branch fraction.

## Prediction

No transfer agreement. Clock perturbations did not reverse the broader early-season loss.

## Decision

Reject the historical weighting as a replacement and measure the release split separately.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-branch-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-branch-20261229.json)
