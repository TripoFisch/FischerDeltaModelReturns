# Can today's warning signs widen uncertainty before misses cluster?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-uncertainty-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Adapting width to weather disagreement reduced the number of failing blocks and worsened the worst one.

## Question

Persistent regional heating or cooling can move several thermometers together. The same-lead range from earlier dates may miss a shift.

## Method

Use the exact median-vintage point forecast and the same risk history as bounds. First vary the error scale with atmospheric disagreement. Compute the root mean squared spread of raw atmospheric departures across the latest three forecast cycles at common target dates, integrated through the current lead. Second use recent water misses, the past seven strictly elapsed days' group root mean square day-one errors. Third use group root mean square elapsed three-day errors. Require four eligible dates per recent window. For each, normalize by the previous 56 complete comparison dates' root mean square signal. The variance multiplier is half constant and half normalized squared signal. Restore absolute intervals and reflected error probabilities by the square root. Use the original range if fewer than 20 historical signals, current signal unavailable or normalizer zero.

## Measured

Require 75–85% realized coverage with a narrower mean interval and lower mean interval score (width plus ten times distance outside) against seasonal, short and smooth for each summer group and year, across all, second week and day 14. For 14 consecutive starts from July 1, require 70% coverage in every block with at least 100 paired station-days. Report both indicator probability errors separately. Missing bands do not count as a success. No change to operational, temperature or fish forecasts.

## Results

Ten of 59 eligible blocks fell below 70% with the disagreement rule, compared with twelve using unchanged ranges. The worst coverage fell from 45.16% to 37.87%.

The recent one-day and three-day water errors gave 74.38% and 75.07% pooled day-14 coverage. Only two of six day-14 comparisons met the full requirements for each alternative.

## Physics

Related forecast cycles can agree on a wrong weather trajectory. Recent misses can arrive too late to signal a new regime.

## Prediction

A tighter average interval did not guard the sharp cooling spell.

## Decision

Do not publish an adaptive uncertainty rule.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-uncertainty-20261229.json)
