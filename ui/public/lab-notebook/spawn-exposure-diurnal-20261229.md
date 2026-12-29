# Is a daily temperature enough for short warm spells?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-diurnal-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Adding the daily heating cycle substantially reduced hourly error. Extra alerts remained a problem.

## Question

Can daily solar heating and nocturnal cooling tell us how many hours actually exceed the temperature screens?

## Method

Overlay a zero-mean diurnal forecast on the initial fortnight estimates. Compare a flat daily prediction, repeating the last day's shape, median of three recent days, and a two-harmonic fit of the prior seven days. Compare the two-harmonic shape with one scaled by the weather range proxy and one with low-flow modulation. Preserve each daily mean. Evaluate only complete observed days for counts. Compare hourly RMSE, annual and river results, degree-hours and the daily event of at least six hours above 17.5°C. Include runs of at least three hours and a ±0.3°C observation perturbation. The 20.5°C and below-11°C cases remain distinct.

## Measured

Against held water and flat predicted days, reduce hourly error and daily error in exposed hours and degree-hours, without extra missed or false six-hour alerts or higher final-day RMSE. Keep all earlier weekly, temporal and measurement checks. Any untestable class remains unverified.

## Results

Across 9,034 complete days the flat prior prediction scored 0.979°C. Repeating the previous profile gave 0.750, a three-day median 0.727 and the harmonic estimate 0.722. Air and flow modulation gave 0.723 and 0.722.

The harmonic method reduced mean absolute error in daily warm hours from 2.068 to 1.366. Misses of six warm hours fell from 1,000 to 288 while false alarms rose from 61 to 258.

## Physics

A zero-mean daily cycle preserves the forecast mean. Its timing and amplitude remain approximations at a point on the river.

## Prediction

The duration gain is substantial, but the false-alarm guard failed.

## Decision

Carry the profile into a paired test with better daily estimates. No alert update.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-diurnal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-diurnal-20261229.json)
