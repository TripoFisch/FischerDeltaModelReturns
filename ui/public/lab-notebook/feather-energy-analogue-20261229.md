# Do past water, flow and reservoir states identify a more realistic warm spell?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-analogue-20261229.html) · Feather heat · 2026-12-29 · completed

Earlier summers helped at the riffle in development but hurt one transfer year.

## Question

A few releases can overwhelm an air-driven model. Does the historical trajectory following a similar start help at Robinson Riffle?

## Method

Match completed summer windows by date, current and trailing mean temperature, change over seven days, storage and total flow. Test date only, date and water, and the full hydraulic state. Compare the five closest distinct previous years, the nearest trajectory, a held current offset, and a seven-day fading offset. For the latter controls retain endpoints and start on the same hourly measurement. Fit solely on pre-2023 history. Choose by 2023 daily RMSE at the riffle. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Use the same thermometer, clock, issue and measured days for comparisons. Retain the last measurement, recent average, earlier thermal model on its valid months and matched peer product if available. Report daily RMSE, MAE, bias and 90th percentile absolute error, week two and day fourteen separately, along with detection, false alarms and missed exposure. Require lower all-day and week-two errors, no increase on day fourteen or tails, no thermometer over 5% worse and consistent timing and input sensitivity. No model decision from a single extreme or a reused outcome.

## Results

The best 2023 daily analogue moved riffle RMSE from 1.018 to 0.841°C. Date-only translation scored 1.088°C. A nearest hydraulic summer scored 1.186°C.

The five-summer translation changed 2024 error from 0.693 to 0.833°C and 2026 from 1.041 to 0.999°C. Six development starts lacked a full hydraulic lookup and retained the thermal fallback where eligible.

## Physics

Similar storage and temperature do not uniquely determine release temperature or how the gates will change.

## Prediction

The direction of the gain depended on the summer, and all eight new daily crossings were missed.

## Decision

Retain the distinct-year scenarios for diagnostics. Reject substitution of their average.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-analogue-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-analogue-20261229.json)
