# Which release estimate agrees with dated river-operation notices?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-operations-20261229.html) · Feather release accounting · 2026-12-29 · completed

DWR's announcement for June 17, 2023 agrees much more closely with the outlet sum than with the published hourly total.

## Question

Are the branch and total differences consistent with published release changes?

## Method

Use dated DWR statements for the known June failures and all available weekly updates over those summers. Compare daily or local-date estimates against co-reported values, including separate release components, explicit announced changes and arithmetic contradictions. Compare GRL over the next six hours as a separate check. Keep rounded public updates out of model fitting.

## Measured

Treat contemporaneous public information as an independent document from the same agency. Do not call operating targets measured truth or count undocumented lead times as forecasts.

## Results

The announced release was 2,500 cfs. The day's median sum was 2,575 cfs and the median reported total was 5,932 cfs. For the 12 overlapping 2023 publication days the mean absolute difference of daily means was 407 versus 643 cfs.

The June 30 statement gives a total of 1,900 cfs but components adding to 2,000. For June 19, 2026 both release feeds had medians near 5,019 cfs versus the stated 5,000 and a downstream median of 7,050.

## Physics

Weekly statements supply dated operating context. An instruction, a measured discharge and a daily average are different quantities.

## Prediction

All 35 dated statements and seven announced changes were used for historical reconciliation only.

## Decision

Keep the operating history as evidence and do not count it as a separate instrument or a known forecast input.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-operations-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-operations-20261229.json)
