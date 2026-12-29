# Can the Sacramento flow records resolve a change of a few minutes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-sources-20261229.html) · River pulse travel · 2026-12-29 · completed

All twelve historical NOAA issues supplied comparable flow forecasts at Bend, Colusa and Wilkins Slough.

## Question

Which dates and hours can support a matched timing test from Bend Bridge to Wilkins Slough?

## Method

Recheck station IDs, discharge units, flags, source times, repeated readings, clock basis and availability for the two 2024 periods. Preserve missing values. Keep an observation history only through two hours before each nominal cycle and require issued NOAA timestamps before the first comparison hour.

## Measured

Exclude all unknown or duplicate-conflicting observation clocks and all unavailable forecast periods. Require comparable target hours at both stations for each pooled method. Report observation coverage and sensitivity to a one-hour clock offset.

## Results

The four winter ensemble issues supported 1,330 of 1,344 shared hours per gauge. All 2,688 fall issue-hours were present at both downstream gauges.

Winter source records lost as many as nine consecutive hours at Bend and Colusa. Later main-stem gaps lasted at most an hour. Confirmed exact repeated readings and unchanged forecast inputs after removing gauges beyond the cutoff.

## Physics

Travel corrections of a fraction of one hour are smaller than the reporting interval. Several gauges can share a gap.

## Prediction

The archival issue clocks and CDEC timing guards passed. These checks cannot recover original live receipt times or the agency rating uncertainty.

## Decision

Preserve missing hours and monitor both the source clock and publication lag in any live follow-up.

## Limitations

These are offline Sacramento River research experiments on the Bend Bridge to Colusa and Colusa to Wilkins Slough reaches. Use the previously studied 2024 CDEC and CNRFC archives, not independent new storms. January to early March is for development, October to early December for chronological transfer. Use no 2025 data. Measured upstream inputs diagnose travel only. Forecast replays use archived NOAA guidance, actual observation delivery times are unknown and no operational changes follow.

The numerical tests are isolated research only. No production change. The archive transfer compares shared NOAA boundary input. The timing test can select different storms within a window.

## Reproduction

Use an isolated workspace and restore the earlier survey, tributary-rain and tributary-route input archives. Follow the offline instructions, then run python -B verify_pulse.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-pulse-sources-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-pulse-sources-20261229.json)
