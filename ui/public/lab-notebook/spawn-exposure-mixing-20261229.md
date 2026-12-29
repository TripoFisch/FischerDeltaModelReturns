# Can branch differences explain lower Feather River thermal errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-mixing-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

Allowing the low-flow and mixed-water temperature difference to evolve improved daily error on three lower Feather stations.

## Question

At FTA a reading is already below the Thermalito outlet. Can changing differences between FTA and a low-flow thermometer predict downstream conditions?

## Method

Use original same-clock total release THA, FTA temperature and an estimated FRA temperature. Test a persistent FTA minus FRA contrast, an anomaly reverting toward the 2021–22 mean seasonal contrast, and a variable share using a fixed cold-source flow proxy and measured total release. Keep FTA as the initial mixed temperature in all cases. Apply changes to FOW and GRL through attenuated estimates. If common inputs are missing, retain the earlier forecast. Do not add branch flow to THA. Preserve full controls and error tests.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

The earlier RMSE was 0.877°C. Retaining the last contrast gave 0.924, and the low-flow share scenarios gave 0.919 and 0.916. Returning the difference toward its seasonal pattern gave 0.756 over 3,062 predictions.

The seasonal difference lowered warm-day misses from 206 to 69 and three-day misses from 19 to three. False daily alarms rose from 201 to 242.

## Physics

The difference contains more than channel mixing. Solar heating and reservoir releases also vary by season.

## Prediction

The estimate improved mean behavior but failed the false-alarm guard.

## Decision

Keep the measured contrast as a research candidate. No change to the operating release calculation.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-mixing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-mixing-20261229.json)
