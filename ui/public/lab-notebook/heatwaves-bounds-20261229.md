# What did a nominal 80% interval really cover on day 14?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-bounds-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

The three-cycle day-14 band covered 79.61% overall while some groups and episodes were poorly covered.

## Question

Summer errors improved under several water models but local cold- and warm-spell bias might invalidate uncertainty bounds. The spring sample is short and water thermometers have no receipt history.

## Method

Apply the original reflected-error range to hold-last, seasonal, short, smooth and the four forecasts in the dose experiment on complete common target days. Compare predictions using all 24 hours to observed means with at least 18 readings. Keep issues separate, pool only the same group and lead in the preceding 56 strictly completed target dates, require 20 earlier local values and 60 in the group. Use absolute-error order statistic ceiling of 0.8 times one plus sample count. Check interval coverage, tails, width, score, probability error and matched RMSE for all leads, week two and specifically day 14. Report unsupported spring separately. No matched external water predictions are archived.

## Measured

Require 75–85% realized coverage with a narrower mean interval and lower mean interval score (width plus ten times distance outside) against seasonal, short and smooth for each summer group and year, across all, second week and day 14. For 14 consecutive starts from July 1, require 70% coverage in every block with at least 100 paired station-days. Report both indicator probability errors separately. Missing bands do not count as a success. No change to operational, temperature or fish forecasts.

## Results

Among 3,482 supported day-14 forecasts the median of three changes had RMSE 1.065°C, versus 1.140°C for the extended control and 1.966°C holding the last measurement. Mean interval width fell from 2.793 to 2.640°C, with a 3.906°C interval score.

Coverage ranged from 74.43% to 85.36% by year and area. Two of six groups met the complete day-14 requirements. Twelve of 59 eligible blocks failed 70% coverage across their available leads. Spring had insufficient day-14 history.

## Physics

Recent errors are useful for estimating aggregate spread. Daily regional extremes are correlated.

## Prediction

These years follow fitting but overlap discovery. Coverage fell to 45.16% in a 2026 cooling block. No issued external model matched this quantity.

## Decision

Retain research bounds only. A pooled coverage percentage does not support local warnings.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-bounds-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-bounds-20261229.json)
