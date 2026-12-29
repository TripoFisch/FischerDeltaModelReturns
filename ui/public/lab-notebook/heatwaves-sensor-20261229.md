# Could an anomalous launch thermometer or missing hours explain the apparent weather gains?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-sensor-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Neither partial days nor a small imposed offset alone explains the apparent gains.

## Question

The stronger transition forecast missed some short sequences despite a better regional mean. Uncertain thermometer offsets and incomplete days can affect a ranking.

## Method

For the preselected transition, advection, overlap and the seasonal, five-day and smoothed controls, repeat the full forecast with starting readings and control forecasts shifted by plus or minus 0.3°C from the issue. Shift no targets or prior fitted curves. Separately repeat scoring on complete days only and on forecasts using the full 24-hour daily mean against the supported observed hours. A shifted measurement is a stress, not a claim about instrument bias.

## Measured

Require the same full, second-week, day 14, 90th percentile and site protections against all three controls on the full and additional calendars in each group and year. Do not replace any primary score or assume any gauge faulty.

## Results

For the transition, summer RMSE fell 7.11% on complete days and 7.03% comparing a full forecast day to the supported observed mean.

A −0.3°C launch shift gave a 7.40% reduction and six summer panels passed. With +0.3°C, the reduction was 6.13% and four panels passed. Rebuilt shifted control metrics matched earlier checks within 3e-15°C.

## Physics

A uniform offset changes the starting heat as well as the short-period anchor. The stress is hypothetical.

## Prediction

The ranking is sensitive to launch offsets and the remaining failures persist.

## Decision

Keep all primary measurements and leave the forecast unchanged.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-sensor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-sensor-20261229.json)
