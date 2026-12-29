# Can the slower river path correct only the moving part of the release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-correction-20261229.html) · Feather release accounting · 2026-12-29 · completed

Changing the timing of the low-flow contribution alone improved all three six-hour discharge comparisons.

## Question

Is a fixed six-hour path for the low-flow channel worth retaining when its share changes?

## Method

The first pass did better in 2023, worse in 2024 and 2026. Leave the current three-hour total in place, then correct the timing of the low-flow increment only. Contrast full, equal split, and a smooth three-to-six-hour range. Try a sensor gate only when the earlier branch and total disagree for three hours. Separate the six-hour local gauge fallback and retain the pre-existing four-way comparisons. Score all earlier clock, outage, support and lead conditions without tuning weights.

## Measured

Keep the frozen forecast gate. Require effects that survive omitting each week, not gains only in previously identified failures.

## Results

With a one-hour cutoff and fixed standard time, spreading the low-flow change over three to six hours reduced RMSE from 5.75 to 4.92, 5.11 to 5.07 and 4.90 to 4.89 m³/s. Error also fell with both cutoffs and clock interpretations across the three summers.

Correctly detected changes rose from 272 to 287 in 2023 and 262 to 267 in 2024. False calls dropped from 190 to 121 and 38 to 33. Both counts were unchanged in 2026. At 12 hours 2024 error rose 0.010 m³/s.

## Physics

Only one path has the extra travel distance. Keeping the reported total preserves the other path's timing and avoids replacing the entire supply.

## Prediction

This is a post-comparison improvement on previously inspected dates. It does not establish a long-lead or independent forecast gain.

## Decision

Keep the distributed low-flow adjustment for independent short-lead testing. No operational change.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-correction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-correction-20261229.json)
