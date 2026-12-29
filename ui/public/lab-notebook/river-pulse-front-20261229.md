# Does a conservative moving front beat a single travel delay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-front-20261229.html) · River pulse travel · 2026-12-29 · completed

A chain of twelve stores reduced hourly flow error in both seasons, but the largest fall crest arrived at the wrong time.

## Question

Can changing water storage as a crest passes resolve the timing that a constant clock misses?

## Method

Use a positive, conservative finite-volume chain with a travel law derived from Sturgeon field section fits. Compare against a constant-speed reservoir cascade and a wide Manning relation. Keep exact channel volume accounts and compare grid refinement. Route both measured upstream and separately issued flow through the same equations.

## Measured

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

## Results

The linear cascade reduced pooled error from 82.16 to 75.91 m³/s in winter and from 84.66 to 81.21 in fall. Fall error in six-hour changes fell from 23.29 to 16.80.

The field-derived moving front lowered Wilkins flow error to 19.21 m³/s in fall but raised Colusa to 130.82. Refining to 24 cells took Colusa to 132.17. The selected linear cascade missed the largest fall crest by two extra hours at Colusa and one at Wilkins.

## Physics

Distributed storage spreads a fast rise while conserving flow. An empirical section relation alone cannot capture the net inflow along the entire reach.

## Prediction

The pooled improvement survived seven-day blocks. The timing requirement failed in both periods, including a different whole-window peak in winter.

## Decision

Keep the cascade for separate storm-matching research only. Do not replace the production wave clock.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-front-20261229.json)
