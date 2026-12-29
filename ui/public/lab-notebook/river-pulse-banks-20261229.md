# Can slower overbank paths explain the long delay into Colusa?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-banks-20261229.html) · River pulse travel · 2026-12-29 · completed

A slower high-flow path helped Colusa in fall but hurt Wilkins. Holding all excess flow for delayed return failed.

## Question

Does temporary storage of the upper part of the flow pulse help when the bypasses are active?

## Method

Separate high-flow volume above a prior winter threshold from the channel core. Test parallel slower routing and an alternative return-storage delay. Compare each against the fast route with no extra path, while the earlier downstream winter relation still accounts for net gains and losses. Check balances, peak changes and agreement with separately reported spills. Missing spill data stay missing.

## Measured

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

## Results

The parallel path lowered fall Colusa error from 117.83 to 108.78 m³/s but increased Wilkins from 21.23 to 24.82. The winter combined error increased from 82.16 to 86.83.

The bank store reached 132.86 m³/s overall in fall. The selected simpler cascade improved the positive Colusa Weir hours from 123.8 to 102.7 and worsened Moulton hours from 31.8 to 45.9.

## Physics

Bypass export does not imply a slow return to this same channel. Only 21 positive Moulton hours remained in the fall comparison.

## Prediction

High-flow storage effects changed direction with the reach and weir. The artificial bank-return treatment had especially large errors.

## Decision

Reject blanket bank return. Investigate individually measured bypass and tributary contributions.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-banks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-banks-20261229.json)
