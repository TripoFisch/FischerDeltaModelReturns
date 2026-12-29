# Can better daily forecasts and diurnal structure reduce hourly errors together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-hybridhours-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Adding a daily cycle to the selected blend made hourly forecasts more accurate and caught many more warm periods.

## Question

In 2023 the zero-mean cycle reduced hourly error but yielded mixed alarm behavior. Will adding a different daily baseline improve the prediction of exposure duration?

## Method

Choose the lowest pooled hourly RMSE diurnal method excluding flat references in 2023. Retain that cycle unchanged and combine it separately with the best daily formula from each of the process, combination, thermal memory, hysteresis and outlet families. Select the lowest 2023 pooled hourly RMSE before the new station transfer. Report every alternative, including the earlier mean plus the selected cycle. Do not select on later event performance.

## Measured

Require smaller hourly MAE and RMSE all days and week two, no larger day 14 RMSE, and smaller errors for hour count, degree-hours and longest run on complete days. Reject more missed or false six-hour days or three-hour continuous spells, compared with flat and prior-cycle controls. Check every river and evaluation year. Do not promote an unsupported class.

## Results

The flat prior calculation scored 0.979°C hourly. The same daily mean with a harmonic cycle gave 0.722. With the blend it scored 0.687, or 0.768 on day fourteen. The cycle and unblended process forecast gave 0.682 overall and 0.773 on the final day.

The blend cut daily warm-hour count error from 2.068 to 1.271 hours. It missed 205 six-hour events compared with 1,000 originally, but raised 272 false alarms against 61. Three-hour continuous misses fell from 1,078 to 121 while false alarms rose from 14 to 181.

## Physics

Short afternoon peaks matter for exposure counts. A repeated shape with a shifted daily baseline can manufacture crossings.

## Prediction

The count and duration gains warrant more trials. The additional false alarms block operational use.

## Decision

Keep the paired daily and hourly method in research and diagnose warm false alarms.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-hybridhours-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-hybridhours-20261229.json)
