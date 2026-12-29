# Will the new thermal rules work away from development data?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-transfer-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The blend lowered two-year RMSE at each of nine thermometers, but the individual years and events showed losses.

## Question

Test upstream forecast changes at a fresh thermometer and replay them broadly downstream without selecting on later results.

## Method

Select lowest pooled 2023 temperature RMSE from each registered forecast family with fixed list order breaking ties. Freeze code, formula choices and all fit and weather hashes before acquiring the new FRA 2024 and 2026 measurements. Compare every alternative against the earlier controls. Change targets after each cutoff in memory and confirm that forecasts are invariant. Test primary, 0.3°C and 5% shifts, one-hour embargo, alternate clock and full observation count. Separate the new target from comparisons with previously studied gauges. Retain all candidate failures. Include 53.5°F at CCR, 56°F at BSF and 65°F for Robinson Riffle from June onward as independent water management screens. Do not infer that another station must meet those objectives.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The frozen choice lowered overall RMSE from 0.678 to 0.640°C, week two from 0.754 to 0.705 and day fourteen from 0.780 to 0.731. There were 9,464 pairs on 1,146 different station-days, with 676 final-day values.

Three Sacramento gauges worsened in 2024. Gridley and FRA worsened in 2026. Only FRA was a newly withheld target. Its pooled result was 0.768 against 0.771 for the prior and 0.762 for the seasonal estimate.

## Physics

The mixed-reach response and hourly profile have physical motivation, but their relative influence is uncertain.

## Prediction

A lower combined error failed to transfer to every campaign, alert and instrument scenario.

## Decision

No promotion. Retain the selection and losses for fresh dates.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-transfer-20261229.json)
