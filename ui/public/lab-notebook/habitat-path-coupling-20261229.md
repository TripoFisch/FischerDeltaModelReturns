# Do paired temperatures and flows identify the right exposure days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-coupling-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Warm and high-flow conditions occurred together at Gridley. The most severe events were routinely missed.

## Question

How well does the forecast distinguish a hot day with low discharge from warm water during a release?

## Method

Use the earlier 2021–22 seasonal quartiles of discharge at the same gauge and the fixed 17.5°C, 20.5°C and 11°C temperature screens. Pair high and low flow with warm Gridley or cool Bend days. Score simultaneous alarms, duration, misses, false calls and events far from both thresholds.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

Above 17.5°C with flow over 109.0 m³/s, Gridley had 354 forecasts for observed crossings in 2024 and 263 in 2026. The reference missed 98 and 19 respectively.

At 20.5°C and the same flow threshold it missed all 28 cases in 2024 and 14 of 15 in 2026. No Bend daily means fell below 11°C in the paired flow sample.

## Physics

A large discharge need not keep a lower river cool when its source or lateral inputs are warm.

## Prediction

The simple coupling changes do not provide a validated warning. A separate date audit counts repeated measurements.

## Decision

Investigate temperature at the managed outlets during the June high-flow spells.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-coupling-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-coupling-20261229.json)
