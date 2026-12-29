# Can a moving weather front be anticipated from successive air forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-front-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Damping a reversed forecast revision worked better than advancing a front from two weather changes.

## Question

Several issued forecasts for one target may converge toward later heating or cooling faster than a median can follow. A persistent disagreement could flag a shift in timing.

## Method

At matched target dates, compare the two most recent one-day revisions in the GEFS control air anomaly. Add the minimum common signed revision to the newest prediction, a half-step average of revisions, or subtract half the latest reversal when successive revisions disagree in sign. Keep the latest air with fewer than three cycles. Use the revised weather inside both the base smooth and the transition calculation. No changes to historical launch air or any later observations.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Advancing an agreeing revision cut summer RMSE 6.52%. The half-step trend cut it 6.37%. Only four and three summer panels respectively passed.

Damping a reversal improved summer error by 7.04%, passing six of six full summer and additional comparisons. Spring RMSE fell 5.17%, but only four spring panels passed.

## Physics

Successive control cycles reveal changing estimates of a front. They do not measure front motion directly.

## Prediction

Reversal damping protected summer results without repairing the persistent spring failure.

## Decision

Keep the damped alternative for research only.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-front-20261229.json)
