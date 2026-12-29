# Do the selected heat and uncertainty methods survive another operating season?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-transfer-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

The selected reach and timing adjustments failed the broader transfer checks.

## Question

Which exposure and interval gains from the 2024 comparisons remain under different 2026 river operations?

## Method

Use all registered 39 launches per season at the same nine thermometers. Select a point proposal by pooled error at Bend and Gridley on 2024, and an uncertainty proposal by 2024 mean interval score across all station leads. Freeze the decisions and evaluate every alternative on 2026. Retain the direct earlier temperature and flow forecasts and holding as references.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

Pooled temperature RMSE over the nine gauges changed from 0.662 to 0.667°C in 2024 and from 0.616 to 0.618°C in 2026. Holding the latest daily mean gave 0.774 and 0.754°C.

The selected interval change improved the 2026 pooled score from 2.794 to 2.776°C while raising day 14 loss from 4.141 to 4.188°C.

## Physics

The earlier forecast still provides a useful anchor across both rivers. The reach and timing controls introduce errors that vary by season.

## Prediction

Neither selected candidate meets the point, uncertainty and paired event requirements together.

## Decision

Keep the previous method. No model or warning change.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-transfer-20261229.json)
