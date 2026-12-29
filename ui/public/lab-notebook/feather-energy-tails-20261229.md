# Do earlier summer trajectories predict the risk of exceeding the warm screen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-tails-20261229.html) · Feather heat · 2026-12-29 · completed

Historical scenarios improved the annual prediction of event probability but missed every new daily crossing.

## Question

Can we identify a warm episode that is plausible but omitted by the central temperature estimate?

## Method

Use the five closest distinct hydraulic summers and an expanded pool of up to 21 years at Robinson Riffle. Compare direct historical levels, current-offset member changes, a one-week decay of that offset, and moving the ensemble center to the selected forecast while preserving deviations. Test a distance-weighted empirical probability and complete-support intervals. Use fixed reporting thresholds of 17.5°C and 20.5°C. Score event frequency and probability, calibration, misses and false alarms at 50% probability with no optimization of this cutoff. Use 2023 Brier score to select the method at the primary screen.

## Measured

Require better Brier score and no increase in both missed and false events, measurement robustness and unaffected primary point scores. Report sample count, distinct dates and sharpness. If events are absent, report that limitation.

## Results

On matched 2024 riffle days the Brier score improved from 0.178 to 0.171. Holding yesterday gave 0.161. In 2026 it improved from 0.135 to 0.121 against a held value at 0.143.

At a 50% decision threshold the annual false calls rose from 45 to 71 and from 17 to 32. On the new dates all five and three warm daily means were missed. Day 14 interval coverage was 69.8% and 61.0%.

## Physics

Several earlier releases can produce similar starting conditions and divergent thermal paths. Distinct years still provide few tail examples.

## Prediction

Improved mean probability scores do not establish a useful warning at the declared decision threshold.

## Decision

Retain the scenario distributions for research and reject automatic warnings.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Retain earlier physics fits in 2021–22. For these separate alternatives use archived analogues through 2022 only, with daily station records beginning in 2002 and outlet reach data beginning in 2014. Select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-tails-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-tails-20261229.json)
