# Should the complete starting discharge discrepancy be kept?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-offset-20261229.html) · Gridley flow · 2026-12-29 · completed

Keeping more of the starting discrepancy did not improve long forecasts consistently.

## Question

Does the provider's starting error persist or disappear during the first fortnight?

## Method

Compare keeping a full starting difference, an absolute offset relaxing over 1, 3, 7 and 14 days, a proportional adjustment and a predictor based on a robust recent release minus gauge difference. Select by matched 2023 hourly RMSE. Keep every case and retain the earlier raw and joined controls.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

Summer 2024 root mean square error was 24.78 for the usual join, 25.16 for a lasting absolute shift and 25.00 for the seven-day relaxation.

Winter error was 80.71 for the join, 81.51 with a lasting offset and 81.31 with a ratio. The apparent summer 2026 release-offset gain omits 298 difficult hours.

## Physics

A persistent level error cannot account for a changed release regime.

## Prediction

No 2023 product supported choosing an offset method. The fixed alternatives failed to improve consistently.

## Decision

Reject persistent and proportional corrections as defaults.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-offset-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-offset-20261229.json)
