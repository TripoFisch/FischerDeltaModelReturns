# How much should shallow storage change the response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-residence-20261229.html) · Feather heat · 2026-12-29 · completed

The assumed afterbay residence time added error in both transfer years.

## Question

Does time spent in the Thermalito Afterbay and the low-flow channel explain missed warm episodes?

## Method

Use published gross capacity and area as scales only. Represent an active mixed volume of one-quarter, one-half or all of gross capacity. Subtract an illustrative 600 cubic feet per second branch from the total indicated release only for estimating a residence time. Test 300 and 1,200 as sensitivities, retaining nonnegative components and checking the exact total. Combine throughflow and heat exchange at the surface. Compare a constant response time and an additional finite-volume heat balance. Choose by 2023 matched daily RMSE. No inference of individual gate operations. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

On the development panel half coupling scored 1.468°C and the full update with half the gross volume scored 1.873°C against 1.254°C without the reservoir correction.

The least damaging development choice moved transfer RMSE from 0.797 to 0.840°C and from 1.010 to 1.101°C. The complete half-volume adjustment reached 1.071 and 1.329°C.

## Physics

Gross capacity and total release do not determine the active mixing volume or separate pumped exchange and irrigation.

## Prediction

Conserved branch totals alone did not improve temperature estimates.

## Decision

Reject the sensitivity as a predictive release model. Seek a measured partition before assigning a residence time.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-residence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-residence-20261229.json)
