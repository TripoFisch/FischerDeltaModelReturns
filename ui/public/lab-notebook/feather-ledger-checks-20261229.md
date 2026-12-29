# Can the release discrepancy be detected without seeing future measurements?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-checks-20261229.html) · Feather release accounting · 2026-12-29 · completed

No stream-selection rule consistently identified the closer release report without additional errors.

## Question

Can earlier operation, station redundancy and continuity check a suspect total when the river changes?

## Method

Compare the measured total and all three measured branches against both an immediate 10% selection flag and a three-sample persistence gate, a finite-status median of available total, branch and lag-consistent Gridley changes, and a conservative release-change limit. Preserve the reported signal separately. Flag rather than silently replace. Test altered clocks, release steps, short bad runs and recent outages.

## Measured

Require fewer errors and false change calls than both source choices on common support in every period and clock. Flag-only results never authorize overriding an observed value.

## Results

In the long 2023 disagreement, 162 three-hour Gridley comparisons gave RMSE of 83.22 m³/s for the reported total and 2.80 for the sum. During the two 2026 discrepancies these were 1.56 and 28.86.

On the supported 2023 conflicts, requiring local corroboration raised error to 20.24 m³/s. A coherent outlet movement alone gave 71.19. Replaying prefixes verified the flags did not depend on future observations.

## Physics

A shared operator, a long low-flow reach and a potentially stale receiving gauge rule out treating any one comparison as authoritative.

## Prediction

Prospective input flags can be computed with launch history. Counterexamples remain even when an earlier gauge agrees.

## Decision

Reject automatic substitution. Preserve simultaneous sources, status and disagreement flags for review.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-checks-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-checks-20261229.json)
