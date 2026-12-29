# Does faster water spend less time heating between stations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-residence-20261229.html) · Temperature and flow exposure · 2026-12-29 · completed

Heating the reach according to the forecast speed worsened temperature estimates at both gauges.

## Question

Can the measured upstream to downstream temperature difference and a forecast discharge change improve warmer days?

## Method

At Bend and Gridley apply the heat-increment response of a parcel moving through a fixed reach. Contrast square-root and inverse-flow duration scaling with no correction, a bounded exponential heat transfer law and a change in diurnal range. Preserve the original forecast elsewhere. Compare all conditions and observed upper and lower quartiles separately.

## Measured

Keep all starts, failures and common supports. Require lower point RMSE and mean absolute error than the earlier temperature forecast overall and on day 14, no station more than 5% worse, no extra primary misses or false calls, and no loss at paired high or low flows. For uncertainty require equal or better mean interval and probability scores, central 80% coverage at least as close to target, and complete-day event scoring. A missing crossing or unusable measurement is not a pass. Treat repeated starts and overlapping events as dependent. No model promotion from this study alone.

## Results

At Bend and Gridley combined, square-root transit scaling changed daily RMSE from 0.759 to 0.779°C in 2024 and from 0.651 to 0.660°C in 2026.

The 2026 alternatives gave 0.670°C for full inverse scaling and 0.661°C for exponential exchange. The selected square-root alternative raised day 14 error from 0.838 to 0.861°C.

## Physics

Residence time contributes to heat uptake, but changing the transit estimate cannot correct a source delivering the wrong water temperature.

## Prediction

No proposed reach adjustment reduced pooled daily error in either season.

## Decision

Reject a uniform transit correction and investigate the actual upstream temperature boundary.

## Limitations

Offline water exposure research at Sacramento River and Feather River thermometers using previously studied May–July records. Compare a 14-day forecast of temperature and flow with the actual conditions at the same site. No fish location, health, growth or compliance outcome is measured. Warm, cold, duration and flow thresholds describe water only. Fit the residual library on 2023. Select a candidate on 2024 and lock it before rerunning 2026. All years are known development data. No 2025 observations and no production change.

The numerical tests are isolated research only. No production change. The forecasts overlap measured dates. These exposure screens describe water conditions, not fish health or location.

## Reproduction

Use an isolated workspace and restore the earlier upstream, spawning-season and Gridley archives. Follow the offline instructions, then run python -B verify_habitat.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/habitat-path-residence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/habitat-path-residence-20261229.json)
