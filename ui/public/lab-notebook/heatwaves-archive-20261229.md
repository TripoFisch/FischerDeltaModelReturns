# Can we recover the full spring and summer temperature tests before changing heat transport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-archive-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Every paired baseline was recovered to numerical precision.

## Question

A forecast score can change when a gauge drops out, a weather vintage is wrong or an unsupported sensor receives weather.

## Method

Recompute hold, seasonal, five-day and extended predictions from the archived water and single-issue weather fields. Rebuild spring hourly inputs, preserving each cutoff. Require exact agreement of repeated clocks, masks and day means against the retained comparisons. Determine where mean error and 90th percentile error are largest, including the 2026 July 29 to August 11 and 2024 September 23 to October 6 starts in the Delta.

## Measured

Stop candidate scoring if the seasonal, short or smoothed paired error arrays differ by more than 1e-9°C or support changes. Require 66,672 summer and autumn plus 10,154 spring station-days. Report missing hours and both event blocks. This is a control check only.

## Results

The archive recovers 66,672 summer and autumn plus 10,154 spring station-days, including 11,188 partial days. There were 5,830 possible days without enough support.

The largest paired difference from saved controls was below 4e-13°C. Fixing a station-axis diagnostic changed none of 54 original candidate arrays. All 43 variants repeated exactly on the early half of each calendar when denied targets and later cycles.

## Physics

The water and air clocks agree with the earlier experiment. Gauge receipt timing remains unknown.

## Prediction

This reproduces a benchmark without testing a model improvement.

## Decision

Use the recovered controls for research only.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-archive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-archive-20261229.json)
