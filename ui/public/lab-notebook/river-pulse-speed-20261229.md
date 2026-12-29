# How fast does the pulse move between Sacramento gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-speed-20261229.html) · River pulse travel · 2026-12-29 · completed

Changing the characteristic velocity helped Wilkins more consistently than Colusa.

## Question

Is travel better described by a daily fitted delay, by the Sturgeon channel clock or by a discharge-dependent wave?

## Method

Test unscaled channel timing, a Manning wave, empirical area derivatives and a fixed historical pulse delay. Include each mapped distance change with the same channel shapes. Measure how much the clock matters beside discharge-dependent speed. Keep the registered rainfall-free historical downstream discharge relation fixed.

## Measured

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

## Results

The field-section clock gave travel times of 34.66 and 10.30 hours. The reference delays were 33.18 and 11.47 hours. Winter pooled RMSE increased from 82.16 to 83.35 m³/s with the field clock.

The Manning control lowered Wilkins error to 20.16 in winter and 19.58 in fall, but raised pooled fall error to 86.11 from 84.66. The section derivative reached 96.82 and 86.86 pooled.

## Physics

A local derivative of storage governs a small wave in a uniform reach. Changes in storage, flood bypasses and unobserved inflow complicate its use over 187 km.

## Prediction

No single unscaled speed displaced the historical lag at both stations in both periods.

## Decision

Retain the existing wave clock and test varying reaches separately with independent storms.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-speed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-speed-20261229.json)
