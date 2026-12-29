# Does the outlet sum explain more of the measured downstream flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-routing-20261229.html) · Feather release accounting · 2026-12-29 · completed

Allowing two distinct arrival times helped on the 2023 release changes and transferred poorly to the other two summers.

## Question

Which reported release is most consistent with Gridley when river delay, storage and mass uncertainty are kept separate?

## Method

Compare simultaneous and fixed 3-hour arrivals, the original 11.336 km flow-area travel calculation, a causal front speed from secant wave theory, and a nonnegative distributed travel kernel. Include a fast outlet and slower low-flow path, plus plausible clock shifts. Report levels, conserved volume, lagged changes, unobserved reaches and parameter uncertainty by year.

## Measured

Require matched release and gauge times and conservation of a steady input. Any validation with actual subsequent release is a historical routing diagnosis, never a forecast.

## Results

The common historical comparison had 1,490, 1,625 and 1,200 hours. Using the outlet sum with a three-hour lag gave RMSE of 5.79, 7.12 and 23.52 m³/s. Delaying only the low-flow component by another three hours gave 4.75, 7.07 and 23.52.

At 100 m³/s the historical cross-section fit implies 2.62 hours. The abrupt and broadened fronts both conserved the 2,592,000 m³ pulse. Their 2023 level errors were 6.12 and 6.05 m³/s.

## Physics

The extra river path can disperse a change. Historical section geometry alone did not reproduce a common delay across release regimes.

## Prediction

Observed release histories support a transport diagnosis only. Future operating changes remain unknown at launch.

## Decision

Keep the separate path as a candidate. Test the timing of changes with the existing total rather than substituting the whole supply.

## Limitations

Rerun earlier comparisons for the Feather River below Thermalito on archived CDEC records only. Use May 12 through July 31 of 2023, 2024 and 2026 for the release ledger. Restrict matched Gridley flow and stage to common dates from May 19. All dates have been studied before, so these are development and diagnostics. Do not use 2025. Compare observations at the same timestamp, then separate lead-time tests with 1–2 hours withheld. Do not infer a forecast from releases observed after issue.

All three summers are development history. Archived observations can reflect later revisions. Release summaries share an operator and the discharge is computed from the measured stage. A flagged discrepancy does not identify a failed instrument.

## Reproduction

Run python -B verify_final.py public from the study directory. The offline replay in reproduce.md needs the original California records, prior NOAA archives and initial forecast arrays. Source, script and output checksums are retained.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-ledger-routing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-ledger-routing-20261229.json)
