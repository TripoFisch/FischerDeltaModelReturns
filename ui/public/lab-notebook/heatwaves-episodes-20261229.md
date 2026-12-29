# Which part of the old water forecast failed in a hot and a cold fortnight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-episodes-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Later estimates of the weather explained only part of two large temperature misses.

## Question

The extended method missed a common summer cooling in 2026 and a fall warming in 2024. A cold start, weather, or the water response could put the error on the same side across sites.

## Method

For the fixed two interior blocks of July 29 to August 11 starts in 2026 and September 23 to October 6 in 2024 compare the prior seasonal, short and smoothed methods by gauge, lead, signed error and supported days. Decompose the smoothed forecast into its seasonal and weather increments, calculate the sum-of-squares difference, and use the archived GEFS estimates of air during the target days to check how much of the error an earlier control cycle nearer verification would remove. Use only targets for which the issue with that target-day air proxy was archived. The proxy is a forecast, not a thermometer.

## Measured

Keep the later-air calculation strictly diagnostic. Never use its future information in any scored forecast. Recompute the same substitution on every eligible summer group and lead as a control. Require exact decomposition and paired measurements. No candidate or reserve release.

## Results

Using the later air proxy cut interior RMSE in the late 2024 warming from 1.237 to 1.181°C across 1,161 station-days.

The 2026 cooling error fell from 0.954 to 0.857°C across 1,176 station-days. The remaining signed bias was +0.524°C.

## Physics

The test detects sensitivity to weather timing. The later air proxy can itself be wrong.

## Prediction

A diagnostic with information unavailable at launch cannot establish better predictive skill.

## Decision

Keep the future-air substitution out of every candidate and investigate avoidable thermal memory.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-episodes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-episodes-20261229.json)
