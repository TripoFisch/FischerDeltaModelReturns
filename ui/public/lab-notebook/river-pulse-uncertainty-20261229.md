# Are the travel differences larger than uncertainty in the gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-uncertainty-20261229.html) · River pulse travel · 2026-12-29 · completed

Spreading the flow improved measured-input RMSE through plausible timing and rating stresses. Forecast gains varied more.

## Question

Which effects survive a one-hour clock shift, a five percent discharge difference and strong correlation between adjacent hours?

## Method

Freeze flow masks and perturb the downstream clocks by plus or minus one hour and ratings by five percent in either direction. Evaluate a seven-day moving-block paired bootstrap for measured-input diagnostics and leave each launch out for forecasts. Report all variants against the original distance and compare forecast improvements against the direct NOAA curve as well. Do not infer a quoted agency uncertainty from these tests.

## Measured

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

## Results

The paired seven-day block range for pooled error reduction was 2.11 to 14.60 m³/s in winter and 0.10 to 9.44 in fall. Gains remained positive under one-hour clock shifts and five percent rating shifts.

Omitting any single fall launch still improved the chain over direct NOAA by at least 36.9 m³/s at 14 days. A deterministic nine-day comparison flipped direction when one launch was omitted. Winter 14-day error was worse.

## Physics

Overlapping launches share one large storm. These ranges estimate sensitivity to sampling or an illustrative sensor error, not instrument precision.

## Prediction

The selected distribution of travel times helped hourly discharge more reliably than it helped the time of the largest peak.

## Decision

Require new storm sequences and individual arrivals before changing live transport.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-uncertainty-20261229.json)
