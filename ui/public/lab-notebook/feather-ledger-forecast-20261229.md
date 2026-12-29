# Can a confidence-aware upstream signal help at Gridley before the next change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-forecast-20261229.html) · Feather release accounting · 2026-12-29 · completed

Shorter and longer paths improve some Gridley launches. A fixed six-hour path performed worse on two of the three summers.

## Question

Do corrected release histories improve short and two-week flow estimates on matched launches?

## Method

Freeze the prior 3-hour arrival, a separate low-flow travel path, confidence-mediated consensus and the same controls from the archive. Score 1–6 hours, 12 hours, daily and day 14, avoiding future releases. Compare the prior matched CNRFC issues where available, and including failures during the 2026 outage. Preserve one-hour and nominal agency timing cutoffs.

## Measured

Preserve the original clocks, fixed six-hour safety checks, high-flow criteria from previous work and all affected dates. Require lower RMSE and MAE across every period and clock than holding and the existing release model for the stated forecast horizon, adequate trigger support and no additional missed or false changes. Keep omitted launches, failure and uncertainty explicit. No promotion from development-only data.

## Results

Across the first common 1–6 hour panel, the six-hour local fallback changed RMSE from 5.60 to 4.64, 5.23 to 5.31 and 2.72 to 3.11 m³/s. The 2023 gain came with 21 extra false calls.

At the July 1, 2026 comparison, using only gauge history before nominal agency issue, the same fallback scored 60.22 versus 3.62 m³/s for the CNRFC ensemble mean on 313 hours. A July 2024 loss also remained. The 2023 GRIC1 field was unavailable.

## Physics

The branch path times are physically different. Abruptly assigning a fixed delay to each can create excess change calls.

## Prediction

No uniform daily or 14-day gain survived. The in-window agency comparisons are sparse historical reconstructions with different data delivery evidence.

## Decision

Reject the fixed-delay replacement and retain the earlier control. Test smoother timing changes separately.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-forecast-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-forecast-20261229.json)
