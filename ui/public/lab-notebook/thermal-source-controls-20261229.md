# How hard is a 14-day forecast below cold-water releases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-controls-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

During 2023, a daily mean was the stronger temperature hold. Instantaneous flow was the stronger discharge hold.

## Question

Each river receives deliberately managed releases. Holding the last thermometer or streamflow can be difficult to beat during steady operations.

## Method

Reconstruct the three fixed controls in 2023 using CDEC temperatures at five Sacramento and three Feather thermometers and discharge or controlled discharge at KWK, BND, THA and GRL. No RDB discharge was observed in the archive. Fit the water cycle and anomaly coefficient separately by gauge. At all 164 issue times verify that every archived regional air field is from the single 20-hour-old control cycle and was recorded as available before issue. Score only cases with a recent launch. Separate seasonal and river panels and preserve unsupported site counts.

## Measured

Stop if a clock, finite-value or input-receipt check fails. Confirm every candidate uses just the prior 14 days and one issued weather trajectory, treats hours through launch consistently and never uses subsequent observed releases. Show errors by control and day, river and season. These controls remain fixed for all tests.

## Results

The 17,835 station-days of temperature had RMSE 1.013°C with the latest reading, 0.971°C holding the latest daily mean and 1.437°C with seasonal relaxation.

The 8,430 discharge pairs had RMSE 34.657, 35.592 and 37.622 m³/s in the same order. Every air input used a single archived cycle with its metadata present before the water issue.

## Physics

The early two-year calendar missed the thermal background in 2023. This reference remains useful as a test of a new forecast.

## Prediction

Neither a raw reading nor a calendar curve is a uniformly strong baseline.

## Decision

Keep all three controls and require identical forecast clocks and targets.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-controls-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-controls-20261229.json)
