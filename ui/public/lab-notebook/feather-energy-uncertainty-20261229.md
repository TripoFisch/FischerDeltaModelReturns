# Do the prediction ranges capture the later heat events?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-uncertainty-20261229.html) · Feather heat · 2026-12-29 · completed

Eighty-percent ranges looked plausible in aggregate while under-covering warm riffle days.

## Question

How much of the apparent uncertainty comes from a thermometer or from conditions that the model cannot anticipate?

## Method

Calibrate only from signed 2023 errors. Test a pooled central 80% envelope, gauge-specific errors, a smoothed lead window and a residual model conditioned on prior thermal variability. Compare observed coverage, width and proper interval score by gauge and lead, including the final day. Report event probability error against a deterministic alert and the prior-year observed rate. Do not fit on the later outcomes. Use 39 launch dates per year in late May through July as the original panel. Add launches at fourteen-day spacing on August 3, August 17, August 31 and September 14 ending September 28. These dates avoid the earlier archived Robinson Riffle samples ending August 2. The other gauges are already open. Keep the original model restricted to its valid season. For an additional weather subset prioritize June 9, July 1, August 3 and August 31. Use only supported starts. If the public solar field cannot be matched, report it unavailable and use an astronomical envelope and issued air in independent alternatives.

## Measured

Require pooled and final-day coverage within five percentage points of 80% and lower interval score than the simple calibrated baseline. Keep station misses and false alarms visible and avoid probability claims from a single season.

## Results

The pooled range covered 84.4% of 2,408 common forecasts in 2024 and 83.4% of 2,140 in 2026. Day 14 coverage was 86.0% and 69.9%.

Conditioning on recent variability gave 84.3% and 81.7% at day 14 overall but covered only 57.1% and 41.1% of the 56 fresh riffle days each year.

## Physics

Errors depend on location and season. Empty recent histories cannot estimate an interval from local variability.

## Prediction

A single calibrated width does not transfer. Even the more flexible rule had worse full-panel interval scores than pooling.

## Decision

Do not publish these as calibrated forecast intervals.

## Limitations

Sturgeon 2.1.3 study. Forecasts use only observations through 08 UTC launch and NOAA forecasts from the prior day at 12 UTC with both field and index dated by launch. Preserve effective and reported clocks. Fit 2021–22 and select in 2023. Previously studied 2024 and 2026 observations remain retrospective checks. Freeze before any new August and September Robinson Riffle observations for 2024 and 2026. No 2025 or reserved periods. No change to live forecasts, alerts or biological advice.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_feather.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-energy-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-energy-uncertainty-20261229.json)
