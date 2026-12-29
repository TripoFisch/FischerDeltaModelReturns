# Why is 2024 upper Sacramento flow error so large?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-storm-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Seven days in November explain 98.4% of the squared error at Bend Bridge during the longer 2024 calendar.

## Question

The locked summer Sacramento forecast exceeded 85 cubic metres per second RMSE in 2024 and was close to holding steady. Did a gauge jump, late storm, large release, or sustained local imbalance dominate?

## Method

With the frozen forecasts, total squared flow error by gauge and unique observed day. Retain all errors. Identify the day and the earliest seven-day interval accounting for the largest shares, comparing the four forecasts. Show sampled upstream discharge changes and differences between observed upstream and downstream flow over the dominant period. Also report raw hourly support and the commissioning hour of the estimate. Audit high daily changes against neighboring observations, storage and flags without deleting them. Rerun the diagnostic on both rivers and years.

## Measured

Diagnostic only. Do not attribute a peak to instrument failure, tributaries, rainfall or an unobserved release without independent evidence. Use future flow only to describe verification. No revised point score, fit or challenger.

## Results

A forecast starting November 18 at 08 UTC predicted 143.20 m³/s on its fifth day. The measured average was 1,382.53 m³/s. The peak date alone contributed more than half the squared error over all its eligible leads.

All 24 on-hour readings were present and unflagged on each of the seven days ending November 22–28. Keswick averaged only about 123.10 m³/s on the peak day.

## Physics

The downstream pulse persisted across successive hours and days while upstream release remained comparatively steady. That warrants checking lateral water inputs.

## Prediction

The locked forecast did not capture the large rise. Repeated target dates amplify the apparent number of independent misses.

## Decision

Keep the extreme in all scores and examine the branch gauges separately.

## Limitations

Post-challenge diagnosis using the original 2024 and 2026 comparisons. The primary results and model choices are already known. No new predictor, model selection, exclusions or changes to the original transfer test. The retrospective records lack gauge receipt times. Weather was archived at issue, hydrology is assessed at measurement time. No matching external issued 14-day water or discharge forecast.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-storm-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-storm-20261229.json)
