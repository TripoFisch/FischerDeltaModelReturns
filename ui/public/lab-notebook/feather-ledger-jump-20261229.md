# Does the stage record indicate a physically plausible release wave in June 2026?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-jump-20261229.html) · Feather release accounting · 2026-12-29 · completed

A temporary stage difference fits the June 2026 discrepancy better than a constant discharge difference. It cannot establish the instrument was wrong.

## Question

Did the return from the long reporting gap create a nearly fixed discrepancy in stage rather than a moving water wave?

## Method

Compare 2026 levels before and after the known outages, using earlier years to construct a robust release-to-stage baseline over the measured discharge range. Separate rising and falling water, sparse support, clock, downstream gauge corroboration and battery. Test an additive stage-offset scenario against an additive discharge-offset control and local stage differences. No measurement corrections.

## Measured

Require matching release histories, uncertainty and an independent staff or pressure record before concluding a sensor fault. A nonlinear rating makes flow and stage dependent. Never delete measured data or publish corrected water levels.

## Results

The first 24 hours after the gap implied a median stage difference of 0.286 m. On the next 271 supported hours, subtracting it in a diagnostic reduced disagreement with delayed outlet supply from 53.34 to 1.78 m³/s. A constant flow shift left 4.71.

After the June 24 step, extending the same stage adjustment would increase the next 96 hours' mismatch from 1.48 to 47.81 m³/s.

## Physics

A nonlinear stage rating explains why a fixed level difference can look like a varying discharge difference. Lateral water, backwater and station behavior remain unresolved.

## Prediction

This is retrospective attribution using known breakpoints. The outlet sum is a comparator with uncertainty, not an independent rating test.

## Decision

Reject direct level correction. Keep the disputed interval in scores and seek independent evidence of the actual river extent.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-jump-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-jump-20261229.json)
