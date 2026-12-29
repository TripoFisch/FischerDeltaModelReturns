# What does the large inconsistency in Thermalito releases represent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-sources-20261229.html) · Feather release accounting · 2026-12-29 · completed

The reported Thermalito total and the outlet sum disagree for nearly a week in June 2023. Which source fits best changes between episodes.

## Question

Is the 2023 total-release mismatch a time, unit, instrument or operations effect?

## Method

Independently decode the three outlet branches and THA from their source bodies. Check measurement units, timestamp conventions, duplicates, quality flags, rounded constants and malformed or isolated values. Identify all intervals exceeding 10% disagreement. Compare simultaneous, individually shifted and daily integrated release estimates, plus the original tests.

## Measured

Reproduce the earlier hourly totals and document source identities. Do not treat conflicting values as verified water or discard them based on preferred model behavior.

## Results

The independent decoder reproduced the prior hourly totals exactly. Disagreements above 10% affected 181 of 1,897 common hours in 2023, none of 1,915 in 2024 and two of 1,787 in 2026.

During the 164-hour 2023 run, the sum was 47.1 million m³ below the volume implied by the total. A shifted time or single isolated observation cannot explain a discrepancy of this duration.

## Physics

One source is an hourly volume converted to a rate. The low-flow reach and Afterbay outlet have different travel times.

## Prediction

Reconciling the reports is an input check. It cannot establish the accuracy of an issued forecast.

## Decision

Preserve both series and show the disagreement explicitly. Neither should silently replace the other.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-sources-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-sources-20261229.json)
