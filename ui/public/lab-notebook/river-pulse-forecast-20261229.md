# Can a locally routed pulse improve issued two-week flow forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-forecast-20261229.html) · River pulse travel · 2026-12-29 · completed

Routing NOAA at Bend through both reaches improved November two-week error over direct NOAA, but failed the winter comparison.

## Question

At the same forecast hours can routing the upstream NOAA forecast improve on holding the last reading and on direct NOAA predictions at each downstream gauge?

## Method

Test all four January and February issues and eight November issues. Score from 20 hours after nominal issue through 14 complete days for the ensemble mean and through nine for deterministic guidance. Compare a local one-reach route and a two-reach cascade driven from Bend. Report each day and issue, peak timing and magnitude at both sites. Withhold later readings until every prediction is formed and verify removal does not change scores.

## Measured

Keep every variant and all issue or station losses. Compare hourly flow RMSE and absolute error at both gauges, plus bias, changes over six hours and high-flow timing. Freeze one nontrivial candidate by the smallest pooled development RMSE with no gauge regression, otherwise follow the least-error contender for diagnosis only. Require better shared-sample RMSE and absolute error at both gauges on transfer, no high-flow timing loss, physically closed balances, no chronology breach and a positive improvement under 7-day block resampling and timing and rating stresses before considering further validation. A corresponding gain over both persistence and direct NOAA is additionally required for any forecast claim. Overlapping forecast issues are not independent replications.

## Results

Fourteen-day pooled hourly RMSE was 250.6 m³/s for the chain, 294.7 direct and 499.0 for holding in fall. Corresponding winter errors were 98.5, 91.0 and 265.8. The deterministic nine-day comparison improved averaged RMSE in both windows.

Day 14 alone rose from 128.4 to 179.5 in winter and fell from 329.8 to 293.0 in fall. The November chain reduced missed high gauge-hours from 1,028 to 773 but increased false calls from 68 to 97.

## Physics

Upstream guidance and the historical downstream relation already captured most of the difference. The added spread reduced sharp spikes but did not correct the clock.

## Prediction

The two-week winter loss and fall timing errors block promotion. The shared seasonal benefit is not an independent forecast win.

## Decision

Retain the existing forecasts. Preserve the full hourly, daily, station and launch comparisons for a targeted follow-up.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-forecast-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-forecast-20261229.json)
