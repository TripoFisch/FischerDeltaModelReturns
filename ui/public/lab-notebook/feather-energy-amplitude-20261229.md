# Do the hours of heating need to move separately from the daily average?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-amplitude-20261229.html) · Feather heat · 2026-12-29 · completed

Daily cycles helped, but adjusting the amplitude gave little advantage over the local harmonic fit.

## Question

How can we recognize a brief warm afternoon without overstating sustained exposure?

## Method

Rebuild a 24-hour thermal profile around the same predicted daily mean. Compare a flat mean, a fitted seven-day first and second harmonic, yesterday, an average of three recent cycles, a projected air-range multiplier, and a training fit to release and forecast range. Preserve every modeled day mean exactly and report all-hour RMSE, six-hour and continuous-duration errors on complete observations. Select the lowest 2023 hourly RMSE on matched support. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

The development hourly RMSE fell from 1.483°C for a flat day to 1.339°C with the harmonic or the fitted amplitude.

In 2024 the fitted amplitude scored 0.8633°C against 0.8609°C with the harmonic. In 2026 it scored 1.0613 against 1.0622°C. All reconstructions preserved their daily mean.

## Physics

Diurnal heating is measurable. The extra scaling used a coarse forecast air range and an assumed relation to flow.

## Prediction

The very small gain changed sign. Sustained exposure remained the larger problem.

## Decision

Retain daily cycles for research and decline the additional flow-based scaling as a default.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-amplitude-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-amplitude-20261229.json)
