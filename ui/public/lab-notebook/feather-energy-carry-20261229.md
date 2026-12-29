# How quickly do the different Feather branches warm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-carry-20261229.html) · Feather heat · 2026-12-29 · completed

Short atmospheric memory beat holding yesterday across all four thermometers in the full annual panels.

## Question

An air-temperature change can reach a narrow reach faster than a broad reservoir. Does one memory time explain both?

## Method

Fit six-hour to weekly one-sided atmospheric memory using 2021 and 2022 archived water and air. Compare carrying the last daily mean, a seasonal curve with persistent departures, a recent water trend and a fitted air-change response. Estimate thermal response separately by thermometer. Compare fitting only consecutive days with fitting a mixture of one-, three-, seven- and fourteen-day changes. Select the lowest common 2023 daily RMSE per family. Retain every alternative. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

The adjacent-day fit with a quarter-day response had 1.548°C development RMSE. Training on mixed horizons gave 1.570°C at the same response time.

In 2024 and 2026 the selected response scored 0.909 and 1.009°C against daily persistence at 1.027 and 1.048°C. The slower restoring model did much better in 2024.

## Physics

The fitted influence of air changes is a thermal response to the local weather proxy. It does not identify gate operation.

## Prediction

The small 2026 gain over persistence did not translate to a dependable replacement of the earlier branch model.

## Decision

Keep the response as a control and examine persistence of release temperature separately.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-carry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-carry-20261229.json)
