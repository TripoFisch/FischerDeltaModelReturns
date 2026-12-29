# Does the weather at the river outperform a Delta-wide air series?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-localair-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Air forecasts at the thermometers improved average temperatures on six separated test launches.

## Question

Some of the thermal forecasts use the same Delta weather proxy several hundred kilometres upstream. Can location improve heating without changing fitted coefficients?

## Method

Re-extract 2 m air at station coordinates from the exact archived NOAA control fields used in the earlier regional proxy. Fix three non-overlapping issues on May 26, June 9 and July 1 in each of 2023, 2024 and 2026. Retain only date-matched controls with verified original bytes, publication by launch, source cycle and support. Compare replacing absolute air throughout, preserving the regional starting level and substituting local changes, and a half-weight adjustment to the local change. Use either the local or the average of local and source air as explicitly labeled alternatives. No refitting on new weather.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

We recovered 405 original NOAA fields over all nine development and test launches. Their published hashes matched. The repeated regional extraction differed by less than 0.00002°C. Local air lowered water RMSE from 1.099 to 1.083 in 2024 and 0.712 to 0.660 in 2026.

Using local changes gave 1.084 and 0.655. The half correction gave 1.090 and 0.682. Averaging along the reach gave 1.082 and 0.650. There were only three evaluation starts per year.

## Physics

The previous Delta proxy was far south of the reservoirs. All estimates use the same coarse meteorological grid and forecast vintage.

## Prediction

An encouraging spatial effect needs more independent launches and stronger station reliability.

## Decision

Keep station interpolation for research. No dated water-temperature competitor was identified.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-localair-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-localair-20261229.json)
