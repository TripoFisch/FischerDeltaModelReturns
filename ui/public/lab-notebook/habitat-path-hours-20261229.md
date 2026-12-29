# Can forecasts identify six warm hours when the daily average is cool?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-hours-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Warm afternoons still occurred on hundreds of forecast days with lower mean temperatures.

## Question

Does a discharge-sensitive daily cycle improve afternoon exposure without biasing the daily mean?

## Method

Rebuild the full 24-hour profile at each site around the earlier selected temperature forecast. Preserve its daily mean. Test instantaneous and lagged flow scaling at paired sites. Compare six-hour crossings and total and longest excess duration using complete days only, including cases below the daily threshold.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

Across the nine gauges in 2024, 413 forecast cases spent at least six hours above 17.5°C without the daily average exceeding the threshold. The reference missed 66. In 2026 there were 405 and 106 misses.

Flow-scaled daily ranges changed hourly error at the paired sites from 0.8013 to 0.8010°C in 2024 and from 0.7384 to 0.7391°C in 2026. They did not change the number of paired warm warnings.

## Physics

Hourly heating and cooling are relevant even when the daily mean remains below the selected screen.

## Prediction

Scaling the daily range left the same missed and false warm calls at the two paired gauges.

## Decision

Keep hourly exposure separate from the daily mean and reject uniform flow scaling of the temperature cycle.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-hours-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-hours-20261229.json)
