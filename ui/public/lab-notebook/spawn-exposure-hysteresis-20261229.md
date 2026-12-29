# Could the daily heating cycle reveal hidden storage and mixing conditions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-hysteresis-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Recent temperature range explained a little of the error in the simple memory method.

## Question

Can a change in water temperature range show where an air-driven model should be more responsive?

## Method

Take the selected 2023 memory horizon. Condition its heat response on the most recent seven-day daily water-temperature range versus its historical warm-season mean. Compare a square-root multiplier, direct bounded ratio and a ratio normalized by observed weather range at launch. Keep new air inputs issue-only and all coefficient fits from 2021–22. Bound multipliers between one half and twice their unmodified values and retain the base estimate where observations are sparse.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The one-day memory method scored 0.730°C. Square-root scaling gave 0.728, direct scaling 0.731 and weather-normalized scaling 0.716.

The weather-normalized calculation still trailed the prior by 0.716 to 0.678 overall and 0.856 to 0.780 on the final day. Daily false alarms rose from 208 to 286.

## Physics

A large daily fluctuation can reflect heating or the arrival of different source water. It does not uniquely identify storage.

## Prediction

The small improvement over the simpler response is insufficient against the prior calculation.

## Decision

Reject the amplitude adjustment as a replacement.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-hysteresis-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-hysteresis-20261229.json)
