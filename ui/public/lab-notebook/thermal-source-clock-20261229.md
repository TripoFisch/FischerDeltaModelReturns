# Can a daylight-saving ambiguity change the river comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-clock-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

All fourteen reporting series showed a missing autumn clock label in each of five years.

## Question

The CDEC JSON request boundary can precede midnight by one hour. A neighboring tidal study found a timing change at other stations. A boundary offset is not yet evidence of a clock error here.

## Method

Preserve the raw JSON bytes, URL, field labels, source units and checksums in per-year archives. Audit date and obsDate disagreements, first timestamps versus requested day, and duplicates and missing labels across the autumn clock change. Keep the primary date plus eight hours conversion. Repeat the independent forecast comparisons after removing the launch-hour water observations and after interpreting records on California civil time. On a possible repeated hour, choose the later instant. Do not supply an extra water observation after the conservative measurement cutoff even if the alternate clock would allow it. Keep training and target measurements on the same clock in each test.

## Measured

Do not adopt a local clock change from a request boundary. Show support differences. Compare the same fixed primary forecasts, signed changes and all primary controls on the supported calendars. Retain failure status on any adverse timing sensitivity.

## Results

Every populated series in each year had 23 distinct hourly labels on the autumn clock-change date, starting at 01:00. The JSON date and obsDate agreed. Summer requests started at 23:00 the preceding day.

In the two challenge years the temperature rule passed 3 of 8 full checks under the primary clock, a civil-time alternative and a last-hour embargo. The flow rule passed 1 of 8 under each.

## Physics

A request boundary alone does not establish a different measurement offset. The civil sensitivity never accepts an observation beyond the conservative cutoff.

## Prediction

Clock uncertainty did not resolve the adverse results.

## Decision

Leave the adapter and earlier timestamps unchanged.

## Limitations

Sturgeon 2.1.3 research study on a new CDEC extraction for the upper Sacramento and Feather. Temperatures in degrees Celsius and discharge in cubic metres per second. Freeze historical 2021–22 fits. The 2023 calendar supports development. The 2024 and 2026 new station targets will be acquired and scored only after locking transfer scripts and choices. No 2025 or protected dates. Existing regional GEFS control forecasts and some short 2026 flow and transit records were already studied, so independence is limited to the new target comparisons. Archived measurement times, no proven receipt histories. No future releases or observations supplied to a forecast. No equivalent external water forecast. No operational changes.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-clock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-clock-20261229.json)
