# How should a storage model cross a documented survey change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-survey-guard-20261229.html) · Gridley flow · 2026-12-29 · completed

The calendar and the change detector agree on the exceptional storage discontinuity.

## Question

The measured storage step landed at July 1, 2024 midnight civil time. Can we protect the launch water balance without converting the step into a fictitious discharge?

## Method

Treat the observed 2024 step as development evidence. Apply an explicit calendar boundary at July 1 midnight in California civil time. Compare fixed standard time and the civil-clock alternative. Exclude a differenced release proxy whenever its two inputs straddle either possible boundary or the immediately adjacent ambiguous hour. Keep the two static gross capacities as explanatory sensitivities. Compare against an unguarded diagnostic and a source-agnostic indicator of an abrupt survey discontinuity, requiring an hourly volume change above 1% of the documented capacity and at least ten times the prior seven-day median absolute hourly change. Preserve raw storage and discharge and retain absent pre-cutoff data.

## Measured

No release imputation, use of later readings, changing provider issue or tuning on winter. A detected discontinuity requires metadata confirmation. The threshold is a warning flag only, never a flood or safety rule.

## Results

The 2024 step appears at 07 UTC July 1 in the primary interpretation, an hour ahead of midnight on a fixed standard clock.

The abrupt-change audit found no comparable step in the other summer panels or winter. The differenced proxy excludes pairs crossing either plausible boundary.

## Physics

The survey changed reported volume. Direct observations should remain untouched, and changing the clock globally would move unrelated observations.

## Prediction

Suppressing a nonphysical differential is a data-quality check. The storage-based forecast still did not pass.

## Decision

Retain this guard in the research calculation. No change to the production adapter.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-survey-guard-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-survey-guard-20261229.json)
