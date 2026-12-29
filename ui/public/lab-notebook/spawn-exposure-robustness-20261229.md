# Can changes survive instrument and timing uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-robustness-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The pooled gains mostly survived timing changes. They reversed under one observation scenario.

## Question

How many warm-day misses remain away from the screen boundary and do any apparent gains vanish when a launch sample is withheld?

## Method

Repeat the selected candidates on common support for one-hour embargo, alternate daylight label including an embargo, and launch-only changes of ±0.3°C and ±5% flow. Also require complete target days and unflagged samples. Retain unchanged observations as the primary test. Report counts, run duration, false alarms and misses on complete all-day support. The perturbations are hypothetical sensitivities. They are not documented instrument accuracies.

## Measured

Score only matched issue, gauge, target and clock. Compare raw hold, daily mean hold, seasonal control and the previous fortnight temperature and local_average flow estimates. Report support, missed and false daily excursions, cumulative degree-days, run lengths and week-two and final-day error. Require lower full and week-two MAE and RMSE, no worse final RMSE, upper-tail error, weekly count or alert score, neither more false alarms nor misses, no gauge RMSE 5% worse, and transfer to each river and year without reversing under time or measurement sensitivity. Empty event classes cannot validate prediction. Keep all failed alternatives visible. No promotion on historical replays.

## Results

Under a one-hour delay the blend scored 0.661 against 0.718 in 2024 and 0.617 against 0.633 in 2026. Restricting verification to full unflagged days gave 0.656 against 0.710 and 0.616 against 0.632. Future masking left the prefix predictions unchanged within numerical tolerance.

Reducing 2026 verification temperatures by 0.3°C changed the comparison to 0.687 against 0.678. Beyond a 0.3°C threshold margin in 2026, missed days fell from 96 to 69 but false alarms rose from 104 to 128.

## Physics

The sensitivity scenarios do not estimate a sensor error distribution. A consistent offset can affect which prediction is closer.

## Prediction

The apparent gain depends partly on the gauge level. Excluding borderline crossings did not remove the additional false alarms.

## Decision

Preserve the primary measurements and report sensitivity alongside them. Do not assume gauge failure.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-robustness-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-robustness-20261229.json)
