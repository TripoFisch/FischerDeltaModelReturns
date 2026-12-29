# Is the downstream instrument consistent with the upstream release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-station-20261229.html) · Gridley flow · 2026-12-29 · completed

Large Gridley flow changes generally had corroborating stage and upstream signals.

## Question

How often do Gridley stage, lower-river flow and Thermalito release agree on abrupt discharge changes?

## Method

Use archived CDEC GRL discharge and stage, THA release and FSB discharge. Check sensor identifiers, units, exact timestamps, missing and revised observations, repeated values, flags and quarter-hour versus whole-hour alignment. Search for drop-and-recovery sequences, allowing a one-hour offset. Retain all valid measurements in primary scores. Show screened results separately and never substitute the upstream release as truth.

## Measured

Use independent quantities as diagnostics. A shared gauge, a correlated release and a second date field do not give independent proof of a bad reading.

## Results

All 18 summer 2024, one summer 2026 and 14 winter threshold changes had a stage response in the same direction within an hour. The 2023 summer had no changes this large.

Thirteen of 14 winter changes also had a matching upstream release signal. Summer 2026 still lacks two starting flow readings at the release triggers.

## Physics

Stage and discharge may share a rating or instrument. Agreement is useful but cannot certify gauge precision.

## Prediction

The primary comparison keeps available flow readings. It does not silently repair a mismatch.

## Decision

Keep the raw series and an explicit mask. Obtain independent field checks for the missing periods.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-station-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-station-20261229.json)
