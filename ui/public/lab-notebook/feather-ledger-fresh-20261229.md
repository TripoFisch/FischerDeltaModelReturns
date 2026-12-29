# Would better flow alone recover missed high-temperature and high-flow episodes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-fresh-20261229.html) · Feather release accounting · 2026-12-29 · completed

Better routing alone did not recover the missing warm, high-flow days at Gridley.

## Question

How much of the earlier exposure error came from forecast water temperature versus discharge source, cutoff or flow transport?

## Method

At the original previously studied Feather launch times and Gridley screens, separate sensitivity to flow, temperature and station coverage. Compare the same flow hypotheses with the frozen earlier thermal forecast. As a diagnostic substitute subsequent measured temperature alone and subsequent measured flow alone. Count misses, false calls, near-threshold readings and distinct dates.

## Measured

Use common complete samples for the original screens and report omitted days and starts. No operational result unless the genuine launch-only combination avoids extra misses and false alarms and improves matched continuous error outside development.

## Results

Across 2024 and 2026 the original screen caught one of 43 positive forecasts for five distinct dates and raised one false call. Replacing the earlier flow forecast with the six-hour fallback left those counts unchanged on common support.

With future measured temperature but the original predicted flow, 13 positives were detected. Measured future flow plus forecast temperature gave nine detections and 14 false calls. All three June 2026 dates were within 0.3 °C of the temperature screen.

## Physics

Temperature and flow have to coincide. The screen is a physical exposure indicator. No fish outcome is measured here.

## Prediction

The two hindsight substitutions show different missed inputs and cannot be counted as usable forecast skill.

## Decision

Do not promote a flow-only fix. Test release instructions and water heating together, keeping uncertainty near the temperature threshold visible.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-fresh-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-fresh-20261229.json)
