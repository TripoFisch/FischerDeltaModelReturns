# Do the mapped station offsets improve flood timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-geometry-20261229.html) · River pulse travel · 2026-12-29 · completed

Relocating Bend and Colusa on the mapped axis did not solve the downstream flow error.

## Question

Does moving the reach endpoints to their measured map projections improve flow at Colusa and Wilkins Slough?

## Method

Use the prior river-axis positions, including the unmodified, bounded, stable-only and projected alternatives. Hold all else fixed while changing distance. Use Sturgeon’s wave clock with channel fits from available field measurements through 2022 and a separate historical-delay control. Compare observations over the same hours and perturb measurement timing and ratings.

## Measured

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

## Results

The stable marker shifts shortened the first reach travel time by 23.4 minutes and lengthened the second by about 24 minutes. Combined winter RMSE edged from 82.16 to 81.98 m³/s.

In fall the same move raised RMSE from 84.66 to 85.01. The Wilkins error rose in both seasons. A 100 m cap reduced the effect but did not reverse the loss.

## Physics

A point identifying a station need not coincide with the effective flow section. The projection alters adjacent reach lengths in opposing directions.

## Prediction

Seven-day resampling allowed an increase or decrease in the pooled error from the stable relocation in each season.

## Decision

Keep the original travel coordinates pending a surveyed cross-section tie and a better paired flow comparison.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-geometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-geometry-20261229.json)
