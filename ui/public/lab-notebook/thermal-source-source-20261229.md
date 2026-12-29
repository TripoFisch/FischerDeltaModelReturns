# Can archived upstream gauges support a separate 14-day challenge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-source-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Eight thermometers and four upstream flow series have enough data for a separate test. Red Bluff discharge does not.

## Question

Earlier Feather experiments cover one short temperature transit. We need measured releases, downstream temperatures and streamflow at the same times over several years.

## Method

Use public CDEC JSON readings for May 12 through December 3, 2021–23. Ask hourly temperature at KWK, CCR, BSF, BND and RDB, streamflow at KWK, BND and RDB, regulated release at THA. Ask event temperature at FTA, FOW and GRL and streamflow at GRL. Keep exact hourly observations at UTC = CDEC time plus 8 h. Detect missing values and duplicate times. Retain source flags. Use 0.5 to 35°C water and 0 to 20,000 m³/s at these non-tidal reaches. No removal against the fitted model or later observations. Exclude conflicting duplicates. Smaller request windows are allowed when needed.

## Measured

Report station coverage and counts before advancing. Require 100 days in each fitting year and 100 days in development with at least 18 hourly readings. Keep unsupported stations out of modeling. A missing source is a gap and is not replaced with a simulated value. Leave 2024 and 2026 acquisition until the evaluation design is fixed.

## Results

Among the retained water and flow series the least complete 2021–23 season was Keswick discharge in 2023 with 169 supported days. Gridley water temperature supplied 198, 202 and 203 supported days.

RDB discharge returned no supported daily means across all three earlier years. Red Bluff water temperature met the independent temperature requirement.

## Physics

This establishes measurement support and the limits of the agency record. Actual receipt times remain unknown.

## Prediction

The extraction does not test a predictive method.

## Decision

Use only the twelve supported series and keep the raw responses in the separate acquisition archive.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-source-20261229.json)
