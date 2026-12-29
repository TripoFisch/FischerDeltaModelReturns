# Can recent heating rates describe a delayed response to a heat wave?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-memory-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

A single thermal response time did not match release and channel dynamics.

## Question

In 2023 the prior forecasts often missed warm days at the new Feather station. Is there a slower thermal response than the daily heating calculation implies?

## Method

Use bounded change in local water temperature per degree change in an exponentially weighted air signal. Fit separate one-day, three-day and seven-day exposure memories on the 2021–22 warm-season archive by absolute water response over one-, three- and seven-day changes. Anchor the trajectory at the last daily mean. Use the latest issued starting air proxy as the initial exposure and the dated future sequence as the only atmospheric driver. Compare all nine thermometers and preserve each station's own coefficient.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The one-day response scored 0.730°C. Three and seven days gave 0.767 and 0.743. The prior scored 0.678 over the same predictions.

The one-day estimate lowered misses from 325 to 255 but increased false alarms from 208 to 283. Its day fourteen error was 0.878 against 0.780.

## Physics

Temperature depends on the changing incoming water as well as recent local heating.

## Prediction

All three simple memory estimates increased total and late error.

## Decision

Reject a single air-memory replacement and test whether the daily range informs response.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-memory-20261229.json)
