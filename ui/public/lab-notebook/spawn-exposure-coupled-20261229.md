# Can we identify warm water coinciding with relatively low discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-coupled-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Joint heat and low-flow alerts were rare and frequently false at Gridley.

## Question

How often are sustained warm episodes also low-flow episodes at gauged points?

## Method

Pair thermometers and flow meters at Bend and Gridley. Require simultaneous daily support. Compare joint events exceeding 17.5°C and below each site's 2021–22 May 26 through July 31 lower-quartile discharge, with median and lower-decile sensitivity. These are descriptive scenarios without assigned ecological flow thresholds. Retain all four previous controls including held temperature and held discharge together. Report misses, false alarms, duration, and the effects of temperature-only or discharge-only forecast updates.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

Requiring more than 17.5°C and less than 81.17 m³/s at Gridley produced 15 positive forecast-day pairs in 2024 and three in 2026. The prior model caught 13 of 18 but raised 64 false alarms. The new blend caught 14 with 71 false alarms.

Holding caught 13 cases and raised 70 false alarms. Bend had no observed joint events on 977 pairs. The lower-decile and median tests are separate sensitivities.

## Physics

Historical quartiles define a local scenario. They do not describe a safe flow or a species requirement.

## Prediction

Low event counts and the increased false alarms preclude an alert change.

## Decision

Reject this joint indicator for production. Keep temperature and discharge errors separate.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-coupled-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-coupled-20261229.json)
