# Could a mixture reduce warm and cold event misses while preserving average temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-combination-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Averaging the prior with the new release response transferred better than the seasonal mixtures.

## Question

Combining errors from several physically motivated forecasts can reduce overreaction to a single heat pulse. Will that transfer?

## Method

Use three predeclared combinations. First average the previous fortnight rule with the local seasonal control. Then give prior and new process models equal weight. Finally combine the local air-independent release and seasonal alternatives using a weight based on prior seven-day water variability relative to the recent departure from seasonal levels. Do not tune weights on target errors. All candidates must preserve the original issue-wise support.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The selected blend scored 0.640°C against 0.678 for the prior. Averaging with the seasonal control gave 0.774. Weighting according to recent variability gave 0.931.

Daily misses fell from 325 to 214 but false alarms rose from 208 to 242. The blend missed 20 three-day runs against 31 previously, with one false alarm in each case.

## Physics

The combination can temper an overreaction. It does not explain the release behavior itself.

## Prediction

Continuous errors improved overall while daily false alarms and some site losses blocked replacement.

## Decision

Keep the blend as the primary experimental comparison for subsequent work.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-combination-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-combination-20261229.json)
