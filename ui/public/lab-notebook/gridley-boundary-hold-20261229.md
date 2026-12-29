# Can the discharge methods transfer to the separate late-winter test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-hold-20261229.html) · Gridley flow · 2026-12-29 · completed

No method cleared the locked late-winter transfer.

## Question

Do any gains in the fixed summer development panel survive independently acquired winter issues and measurements?

## Method

Seal scripts, dates, methods and development results before collecting the late-winter targets and provider archives. Test all registered methods and the 2023-selected alternatives without recalibration. Compare dates weighted equally, with other summer years separately, and omit individual issues one at a time. Fixed cycles begin at 12 UTC the day before the 08 UTC launch. Analyze May 26, June 9, July 1 and August 3 in 2023 for development, then the same dates in 2024 and 2026. Add February 1, February 15, March 1 and March 15 of 2026 after locking, provided the archives are supported and outside any protected date. Preserve unsupported starts. For the initial six hours also retain event-triggered starts when the previously defined pulse threshold is crossed using only earlier measurements. Use all raw eligible hours, including unfavorable ones.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

Across 1,339 measured winter hours the usual transition gave 80.71 m³/s, holding the gauge 62.69 and the selected release 66.50. Day fourteen errors were 118.59, 87.75 and 92.58.

Omitting February 15 reversed the apparent advantage of persistence, 55.61 against 55.46. The four issues do not establish a stable seasonal ranking.

## Physics

Real shifts in reservoir releases are plausible. The present archive cannot identify the part known to operations before each issue.

## Prediction

The stored choices were fixed before acquiring winter. No emergency substitution, extra date or weaker test was used.

## Decision

Retain current behavior. Obtain additional independent issue periods and time-stamped release schedules.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-hold-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-hold-20261229.json)
