# Does an explicit sunshine estimate improve a warm-water forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-light-20261229.html) · Feather heat · 2026-12-29 · completed

Seasonal solar geometry helped slightly on the supported subset. Raw forecast radiation did not.

## Question

A cloudier day can supply less energy even at the same air temperature. Does surface radiation help?

## Method

On the declared weather subset compare the selected air-only response with incoming shortwave departures from the starting day, a projection after removing the component correlated with daily air range, and a clear-sky astronomical baseline. Scale temperature increments by branch flow and the fixed surface footprint where the image resolves it. For the low-flow and outlet windows test a broad range of illustrative surfaces without treating broken pixels as a survey. Apply a separate afterbay heat-capacity response. Preserve a partial-response sensitivity and choose on supported 2023 dates only. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

The selected clear-sky surface scenario moved daily RMSE from 1.124 to 1.066°C in 2024 and 0.891 to 0.866°C in 2026. Direct incoming radiation at the central footprint gave 1.160 and 1.510°C.

Holding the measured daily mean gave 0.678°C on the three supported 2026 launches. The clear-sky change added one missed six-hour warm day while removing two false alarms.

## Physics

The astronomical adjustment is insensitive to local cloud and shade. The daily heat budget still lacks measured branch exchange.

## Prediction

The apparent gain over the paired model did not beat the held value in both years. One of the four 2026 solar windows was incomplete.

## Decision

Keep the energy scale for further tests, without applying the correction to forecasts.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-light-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-light-20261229.json)
