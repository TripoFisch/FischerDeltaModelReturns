# Can the two better branch forecasts coexist?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-paired-20261229.html) · Feather heat · 2026-12-29 · completed

The joined historical forecast improved all four thermometers in development and regressed on the early transfer panels.

## Question

The historical match helps the riffle and a partial paired correction helps below the outlet. What happens when the two estimates are applied at the same time?

## Method

Freeze the lowest 2023 daily RMSE analogue for Robinson Riffle and the lowest 2023 daily RMSE shared branch alternative for the three lower thermometers. Combine their estimates on disjoint sites. Fit the extrema alternatives only to 2021–22 observations and select on the 2023 daily minimum and maximum errors. Compare the combined forecasts with the physical root, preceding branch blend on its valid season, a held measurement, and the same starting day repeated. Preserve the earlier forecasts at all five Sacramento thermometers and report their pooled result separately. Audit fallback frequency, final-day errors and exposures by gauge. Keep the date lock intact. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

The earlier branch model's 2023 RMSE fell from 1.331 to 1.139°C. In 2024 it moved from 0.769 to 0.863°C and in 2026 from 0.811 to 0.952°C.

Day 14 in 2026 deteriorated from 0.958 to 1.188°C. On new late-season riffle dates the paired method still missed every daily warm crossing.

## Physics

Two disjoint estimates maintain separate thermal histories by thermometer. They do not impose a measured water or energy balance at the junction.

## Prediction

The development gain reversed. Even the clock and measurement sensitivity tests retained the loss.

## Decision

Reject the combined replacement. Keep the earlier model and the late-summer data for future diagnostics.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-paired-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-paired-20261229.json)
