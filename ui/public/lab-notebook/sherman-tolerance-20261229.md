# How does the parallel-path solution behave as the new opening vanishes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-tolerance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The small inlet approaches the existing solution in mean concentration but still affects individual timestamps.

## Question

A new channel can change integration or gate decisions even when exchange is negligible. Are the computed changes robust?

## Method

Use the predeclared 0.2% and 1% sections and independent checks against the previous minimum-valve law. Compare discharge, aperture times, first net volume, mass closure, donor strip, circulation hours and salt error at all stations. On October 3 add 0.04% and a variant with zero initial current in the new path. Stop if the limit remains appreciable with a vanishing aperture. Do not infer tidal circulation from fluctuations near zero.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

On October 3 the 0.04%, 0.2% and 1% links changed average point predictions by 0.076, 0.393 and 1.920 µS/cm against the matched valve law. Maximum changes were 1.14, 21.53 and 296.38.

The 1% change won 11 rather than 10 of 15 strict tests against DSM2. There were no original station-band losses above 5%, yet the median second-week relative change was positive by 0.00018% against ordinary water and 0.00016% against the revised numerical control.

## Physics

The limiting change is small on average. A large maximum at 1% and changing internal operations make a small advantage uncertain.

## Prediction

The difference from the median threshold is negligible in practice, and the frozen threshold still applies.

## Decision

Keep the limit checks. No numerical relaxation and no promotion.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-tolerance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-tolerance-20261229.json)
