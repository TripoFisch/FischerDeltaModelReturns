# Does the downstream thermal pulse arrive when the model expects?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-timing-20261229.html) · Feather heat · 2026-12-29 · completed

Downstream heating followed a measurable delay, but imposing the entire upstream cycle hurt forecasts.

## Question

Can an observed lag among the outlet, wildlife area and Gridley separate local heating from incoming water?

## Method

Measure lag using 2021 and 2022 complete hourly readings and differences against the previous day to suppress daily phase. Test zero lag, a constant best lag between one and 24 hours, and a lag classified by total release above or below the training median. Preserve the source timestamps and per-year peak correlations. Fit on adjacent reaches only. Require a causal propagation calculation without later measured upstream water. Compare upstream-only transfer, a local forecast and a partial mixture by 2023 hourly RMSE. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

Low versus high releases shifted the best fitted delays from four to three hours from FTA to FOW and three to two hours from FOW to GRL.

Flow-dependent propagation increased hourly RMSE from 0.863 to 0.964°C in 2024 and from 1.061 to 1.105°C in 2026. Fixed delays gave 0.953 and 1.102°C.

## Physics

A delayed response can coexist with simultaneous local heating. Correlation cannot identify the heat carried by an individual parcel.

## Prediction

Passing a full upstream daily shape downstream regressed against local timing.

## Decision

Keep the local cycle. Preserve travel time as a diagnostic for the release study.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-timing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-timing-20261229.json)
