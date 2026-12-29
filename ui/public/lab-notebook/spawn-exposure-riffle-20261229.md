# Does the low-flow reach have a predictable temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-riffle-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The new station exposed the difference between predicting average temperature and predicting excursions.

## Question

Establish an independent thermometer above the Thermalito outlet. Can an upstream low-flow signal carry useful information beyond a held reading?

## Method

Retrieve only 2021–23 hourly and event CDEC 25 at Feather Mile 61.6 for fitting and development. Score three thermal alternatives to the frozen raw, last-day and seasonal controls. Fit persistence of seasonally adjusted anomalies against GEFS air anomalies and model relaxation toward an air-driven equilibrium. Compare a recent anomaly held against forecast air, a damped recursive update and an exponentially decaying blend of them. Compare with the earlier formula for a thermal outlet under fortnightly memory. The later 2024 and 2026 hourly and event responses must remain unopened until the transfer lock. Include 53.5°F at CCR, 56°F at BSF and 65°F for Robinson Riffle from June onward as independent water management screens. Do not infer that another station must meet those objectives.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

On 1,077 matched predictions, the 2023 choice scored 0.777°C against 0.771 for the prior memory rule, 0.762 seasonal and 1.007 holding. The recursive candidate alone reached 0.732. The immediate-air response scored 0.945.

The 2023 choice caught seven of 121 daily warm crossings with 19 false alarms. It caught none of the twelve three-day run cases. Even the lower-error recursive method caught only four daily crossings.

## Physics

The low-flow reach has a measurable temperature cycle. A slow seasonal and weather response leaves many deviations unexplained.

## Prediction

The apparent alternative win is a secondary result after transfer. It does not validate a site warning.

## Decision

Keep the station in the test set. Investigate local heating and operational variation before re-evaluation.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-riffle-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-riffle-20261229.json)
