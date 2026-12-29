# Is the 2023 total release carrying a stale Afterbay component?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-frozen-20261229.html) · Feather release accounting · 2026-12-29 · completed

The implied Afterbay contribution stayed nearly fixed while the outlet feed changed. A flat signal flags the discrepancy but cannot pick a winner.

## Question

Can a nearly constant hidden contribution be diagnosed before the total becomes obviously inconsistent downstream?

## Method

The initial 2023 review found a near-constant implicit Afterbay component. Define a causal detector using six consecutive measured hours, an inferred release spread no larger than 0.2% or 10 cfs, and either a source shift above 10% or persistent disagreement with the independently archived outlet. Run it on all years with alternative windows of three and twelve hours, date and raw sensor controls and synthetic changes. Report where it flags real steady flow.

## Measured

Use a flag for investigation only. No substitution unless all sites and seasons improve against each source without additional false changes. Treat overlap and agency dependence as limits.

## Results

During 164 hours the component inferred from the total stayed between 5,145 and 5,149 cfs while the outlet ranged from 1,779 to 3,364 cfs. The six-hour flag covered 178 of 181 discrepant hours in 2023 and none in 2024 or 2026.

In a synthetic step with a stale measured outlet the original flag chose the wrong stream for 31 of 36 hours. Requiring independent movement or a downstream check fixed the simple case, then failed for 55 of 60 hours with a misleading receiving gauge.

## Physics

A frozen component is one possible explanation. Genuine steady releases and shared telemetry can produce the same flat signal.

## Prediction

The causal detector worked on the historical episode. The alternative sensor failures prevent confident automatic correction.

## Decision

Keep a diagnostic signal only and preserve both original inputs.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-frozen-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-frozen-20261229.json)
