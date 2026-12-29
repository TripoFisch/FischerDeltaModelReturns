# Could field observations after the cutoff change what was fitted?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-field-time-20261229.html) · Field hydraulics · 2026-12-29 · completed

Earlier fitted predictions were unchanged after removing later measurements.

## Question

The public archive is reissued retrospectively. Are the measured outcomes themselves isolated from the earlier geometry estimation?

## Method

Select whole visits before January 1 UTC of the applicable fit cutoff and require identical earlier models after removing all future measurements. Report agency modification clocks separately from observation time. Carry simultaneous or conflicting records and preserve the original source issue. Keep every model feature free of measured validation geometry, except for named oracle diagnostics. Fit 2017–20 and 2017–22 once respectively.

## Measured

Require coefficients or test predictions identical under removal of all later observations. No inference about actual operational availability from an updated archive.

## Results

Every one of the 28 eligible earlier fits and 30 eligible final fits passed the time-keyed prediction check. All 27 and 29 unique-visit variants also passed. No field visit identifier crossed a year boundary.

Current agency modification times span October through December 2026. Those clocks are later than the historical survey periods, so this exercise cannot reconstruct the exact data available during an earlier publication cycle.

## Physics

Visit time and revision time answer different questions. The isolated check tests only the former.

## Prediction

Time isolation supports a retrospective conditional estimate. It cannot verify a real issued forecast.

## Decision

Retain strict event-time filtering and keep the later revisions visible in interpretation.

## Limitations

Sturgeon 2.1.3 field geometry research using only 2017 through 2024 USGS channel measurements from registered Bay watershed shape sites. No 2025, other pre-existing sealed forecasts, in-flight experiment scores or live systems. Earlier 2017–20 measurements support development fits with 2021–22 comparisons. Refit once through 2022 and freeze for the 2023 and 2024 survey checks. Hold years separate. Development source schemas and isolated earlier operating contexts may have been seen in other experiments. All inputs are retrospectively revised observations indexed by field time. A hydraulic reconstruction at measured flow cannot claim issued forecast skill, independent discharge prediction or a production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived survey responses. Follow the offline instructions, then run python -B verify_surveys.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-crosssections-field-time-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-crosssections-field-time-20261229.json)
