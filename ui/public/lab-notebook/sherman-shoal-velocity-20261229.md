# Does sluggish shallow flow need separate momentum and storage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-shoal-velocity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Only the minimum-width case with the sluggish fringe passed the station screens. The gain is small enough to demand further tests.

## Question

Treating a vegetated or shallow margin like the entire channel fails. Can a narrowed momentum strip at the receiving route avoid a fictitious wide fast current without discarding the extra storage?

## Method

For each of the two previously studied positive-mask widths, take the ratio of old to total width at zero native elevation as a motion bound for 281. Test that severe bound and its half-restored counterpart in the active-strip solver while retaining full stage-volume curves and the minimum-law control. Require finite factors throughout, unchanged channel count and mass. Distinguish a storage-only end member from a measured resistance coefficient.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

Restricting moving width while retaining the full water inventory improves 144 of 233 comparisons. Mean station-relative conductivity error falls 0.120% overall and 0.145% in the second week. Strict comparison wins rise from 10 to 11 of 15. Average error falls from 607.94 to 607.07 µS/cm against 616.17 for DSM2.

The restored panel improves just 0.00019%. The less restricted and wider alternatives have one, three and nine losses greater than 5%.

## Physics

Separate storage and conveyance can control the same geometric perturbation in different ways. Their effective ratio is a mechanical bound.

## Prediction

The accepted screening case passes against both initial controls but leaves held-reading wins at 96 of 231. Mean discharge error increases by about 0.17 m³/s.

## Decision

Carry the minimum-width bound into a paired initialization check. Leave other variants and all live settings unchanged.

## Limitations

No simultaneous vertical and lateral velocity measurements confirm the moving fraction at this site.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-shoal-velocity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-shoal-velocity-20261229.json)
