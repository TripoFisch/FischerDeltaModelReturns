# Can a downstream temperature objective predict changes in upstream releases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-policy-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

All three attempts to model temperature control worsened overall Sacramento error.

## Question

When cold water is managed to meet a downstream objective, does an approximate feedback controller improve the Sacramento forecasts?

## Method

Use a fixed 53.5°F reference at CCR as a physical scenario based on the documented strategy. Compare three release-response alternatives to fortnight. First relax toward the objective over a week. Then use a bounded three-day closed-loop estimate with carryover of warm deviations. Finally reduce control when the latest seven-day average is far away from target and use a short integral correction. Pass upstream changes through the Sacramento chain with delayed attenuation. Freeze rates before challenge. Inspect daily mean crossing 53.5°F at CCR and 56°F at BSF as additional management screens. These are neither agency compliance tests nor agency forecast values.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The earlier estimate scored 0.504°C across five thermometers. Relaxing toward the objective gave 0.513, the shorter controller 0.546 and the version with reduced intervention 0.557.

At CCR the selected release response changed daily management-screen misses from 69 to 67 and false alarms from 167 to 179. At BSF in 2024 it increased false alarms from 80 to 105.

## Physics

The management objective is documented. The actual schedule of adjustments, release depths and constraints is absent here.

## Prediction

A simple relaxation cannot represent those decisions reliably.

## Decision

Reject an assumed controller as a replacement. Seek dated operating plans.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-policy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-policy-20261229.json)
