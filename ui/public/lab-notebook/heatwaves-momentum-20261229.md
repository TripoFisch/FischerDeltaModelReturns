# Can a measured heat tendency predict an incoming thermal pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-momentum-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

A short-lived measured heat tendency cut summer error by 7.19%, with a persistent spring failure.

## Question

A first-order adjustment assumes immediate response to surrounding air. Moving water and exchange with slowly heated material may maintain yesterday's residual tendency after the meteorological impulse.

## Method

Use only earlier measured 2021 and 2022 water and air proxies to estimate lag-one residual persistence after subtracting the original air and retention balance. Keep absolute correlations clipped to the unit interval with original sign. Test the most recent innovation propagated by this coefficient, a robust mean of the last three daily innovations carried by water retention, and the same innovation propagated only with group agreement in sign and bounded by median peer magnitude. Compute launch innovations from weather proxies available at issue. Missing support gives zero impulse. Add the decaying impulse to transition at half weight. No linear extrapolation beyond the existing maximum lead.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

The lag-one approach passed all six panels on each summer calendar and four of six spring panels. Pooled spring RMSE fell 4.94%.

Carrying forward the last three days with a water decay cut summer error 3.09%, or 6.56% when peers also supported it.

## Physics

The residual includes unmodeled heat transfer, measurement noise and weather error. Their contributions cannot be separated here.

## Prediction

The brief impulse is promising, but the two 2023 spring comparisons remained adverse.

## Decision

Keep the brief impulse in research only and check both excursion counts and uncertainty.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-momentum-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-momentum-20261229.json)
