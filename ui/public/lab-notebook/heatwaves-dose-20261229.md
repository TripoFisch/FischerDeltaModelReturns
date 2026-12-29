# Do smaller water errors improve the duration of fish temperature exposure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-dose-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Better average water scores helped both temperature windows and still left local mistakes.

## Question

A smaller average error can still move the forecast to the wrong side of a temperature threshold. We need the number of days and false as well as missed excursions.

## Method

Freeze four water forecasts before reviewing either indicator. Compare the median of three changes, the residual autocorrelation, the bias-adjusted transition using the simple mean and the unadjusted transition to hold, seasonal, short and smooth. Use 24 forecast hours and at least 18 measurements per day. Count days with daily means outside the white 9 to 24°C or green 11.9 to 21.9°C inclusive range in complete seven-day spans. Also repeat the daily checks with each measured threshold distance greater than 0.5°C, for sensitivity only. Separate misses, false alarms and direction. These temperatures do not determine fish presence or safety.

## Measured

No increase in misses or false alarms for either daily indicator in any year, group, season or week compared with seasonal, short or smooth. Require lower count MAE and RMSE and no worse probability score for any excursion in each complete-week panel. Keep unfiltered evidence primary. Empty event cells cannot establish detection. No fish or public change.

## Results

Across 66,672 July–November gauge-days, the three-cycle median cut missed green excursions from 3,393 to 2,952 and false alarms from 3,029 to 3,013. Missed white excursions fell from 1,052 to 973, with 2,080 false alarms versus 2,139.

Across 9,111 complete summer and autumn gauge-weeks, mean absolute count error fell from 0.666 to 0.611 days for green and 0.332 to 0.319 for white. The three-cycle method passed 11 of 12 and 4 of 12 weekly comparisons respectively. The spring test added 1,177 complete weeks.

## Physics

An excursion is the daily water mean crossing a project threshold. Gauge temperature does not establish a fish's position or exposure.

## Prediction

The four alternatives improved selected pooled scores but none protected every period and indicator.

## Decision

Keep the earlier fish indicators unchanged. Do not interpret a daily threshold as a fish prediction.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-dose-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-dose-20261229.json)
