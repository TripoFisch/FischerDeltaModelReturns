# Is the frozen width at McCormack-Williamson plausible at the 2026 tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-aperture-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The apparent difference from the proposed 402 m opening is not a basis for widening the model.

## Question

Earlier designs and later construction reports describe different western openings. Can a survey-supported range account for the tidal exchange?

## Method

Use the pre-existing tidal pool and openings, preserving the land area, existing model node and water surface. If the active simulated pool has no duplicate, bracket the width with measured lateral links and the August 2024 intended 1320 ft, independently checking the earlier design. No bed lowering from remote sensing alone. Rerun the October 3 pilot then the six development dates where possible. Check changed initial water and transfer of salt, and downstream site effects.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

The western link has a continuous width of 300 m in the eroded surface and 320 m untrimmed at the modeled crest level. The existing total of about 300 m falls within that interval.

The earlier concept length exceeds both measures. The October pilot file lacks the compiled reservoir and the only compiled case has no matching as-built invert measurement.

## Physics

A design target, open-water surface and hydraulic section have different meanings. Hydroflattened data cannot identify a deeper bed.

## Prediction

There is insufficient evidence to test a wider compiled reservoir on common dates.

## Decision

Leave the original width intact and preserve the survey as an independent check.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-aperture-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-walnut-aperture-20261229.json)
