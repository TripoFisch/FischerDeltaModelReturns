# Does the thermal response survive the first late-summer riffle test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-transfer-20261229.html) · Feather heat · 2026-12-29 · completed

The frozen 2023 improvements did not transfer cleanly to the next two summers.

## Question

The earlier experiment missed most Robinson Riffle warm days. How much can the revised physics improve beyond the period used to develop it?

## Method

Freeze the selection, development inputs, scripts and clocks before retrieving the first unseen Robinson Riffle August and September 2024 and 2026 records. Select the lowest common 2023 daily RMSE from each family and overall. Select timing by hourly RMSE. Use 2021–22 fits for all physical coefficients. Rerun with every measurement after each issue masked, remove the final observation hour, shift summer labels, perturb initial water by ±0.3°C and discharge by ±5%, then move verification temperatures separately. Keep all matched, adverse and unsupported cases visible. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

Keeping five Sacramento gauges unchanged, the nine-site RMSE in 2024 moved from 0.662 to 0.632°C with the thermal model and 0.711°C with historical summers. In 2026 it moved from 0.616 to 0.684 and 0.698°C.

At the newly opened riffle dates the paired model scored 1.035 and 1.620°C against 1.189 and 1.599°C holding yesterday. The final day lost to that control in both years.

## Physics

Measurements after each issue could be removed and the physical predictions reproduced exactly. That check does not prove real-time publication of revised sensor readings.

## Prediction

The original-date historical pair lost under both clock interpretations, withholding the last hour and the initial and verification perturbations.

## Decision

Keep the previous branch control. No model, web or advisory changes.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-transfer-20261229.json)
