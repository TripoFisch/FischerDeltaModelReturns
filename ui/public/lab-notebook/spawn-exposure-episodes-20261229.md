# Can the earlier temperature gain predict sustained warm or cold water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-episodes-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

A reasonable daily temperature forecast still missed sustained heat, especially at the riffle.

## Question

A thermometer can yield a good seasonal mean while missing the duration of a warm pulse. How often did the previous forecast anticipate those events?

## Method

Evaluate all eight upstream sites, with the six river thermometers beyond the sources reported separately. Use daily temperatures greater than 17.5°C as a primary warm screen. Test greater than 20.5°C and below 11°C separately. Report daily errors, false alarms, misses, complete-week counts and uninterrupted runs of three days or more on complete fortnights. Repeat excluding observations within 0.3°C of the threshold and evaluate duration in degree-days.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

Across 9,464 paired daily predictions the prior calculation missed 325 warm crossings and raised 208 false alarms, compared with 536 and 227 for holding. For three-day runs, misses fell from 57 to 31 and false alarms from seven to one.

The Sacramento gauges had no daily means above 17.5°C in these windows. The subsequent blend missed 153 of 558 cold Sacramento cases and 164 of 188 lower Feather cases above 20.5°C. At FRA it caught four of 121 warm crossings.

## Physics

The screens describe water exposure only. The same measured episode is often represented at several lead times.

## Prediction

The overall error gain did not establish detection at a new site or during high heat.

## Decision

Keep daily means, duration and high-temperature misses as distinct research measures. No alerts changed.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-episodes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-episodes-20261229.json)
