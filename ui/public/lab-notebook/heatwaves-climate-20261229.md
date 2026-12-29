# Is spring water remembering an inlet colder than the annual norm?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-climate-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

A persistent water anomaly sometimes rescued the spring average and often hurt late leads.

## Question

The smoothed forecast and its recent-air alternatives let a cold 2023 spring return toward normal too quickly. Sustained inflow and sustained weather can keep the background different from a multi-year seasonal curve.

## Method

Keep the three-vintage median transition forecast. Estimate a local temperature offset from 14 water departures ending at launch, requiring at least 10 complete values, or use zero offset. Replace the anomaly removed by thermal relaxation relative to that background. Test three backgrounds. First use the station median. Then use median water only for the portion of the heat loss not already balanced by forecast air. Finally keep only the departure supported in sign by both the median and launch water, bounded by the smaller magnitude. Apply the same exact offset response of the seasonal and mixed water components. No direct discharge observations are available, so the mechanism remains provisional.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Restoring the whole median background reduced summer RMSE by only 0.53% with one of six panels passing. Requiring agreement with launch water helped all six spring averages but protected three spring panels.

Restricting the response to the unbalanced part of the heat loss cut summer RMSE 6.33% and passed six panels. Two spring panels still failed.

## Physics

Sustained departures are consistent with a different water supply but weather and instrument offsets can imitate them.

## Prediction

Retaining an entire fortnight's anomaly is unreliable. Even a physically bounded fraction missed protections.

## Decision

Do not change the seasonal curve or infer a new discharge from temperature alone.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-climate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-climate-20261229.json)
