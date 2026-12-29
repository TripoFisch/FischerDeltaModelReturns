# Does the lake need a small persistent route, rather than a uniformly broad channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-corridor-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An image-based narrow connection improved matched flow and salt results, with a late loss at Dutch Slough.

## Question

The wider route reduced average flow error but hurt many salt records. Can the mapped deep path set a smaller, independent active fraction?

## Method

Use the five pre-existing cross-lake cuts and two-date masks. Obtain the contiguous width available at progressively deeper terrain ranks with full uncertainty on datum. Compare model width at the reference 1 m stage. Derive two constant bounds from the narrowest contiguous deep path and from the median. No use of predicted or measured errors to set the width. Test these widths by conservative redistribution from 297 to 281 across all six dates, without further adjustment.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

At the deeper quartile of the positive optical mask the five continuous spans were 140, 230, 240, 340 and 450 m in increasing order. The minimum and median gave shares of 3.748% and 10.109% transferred from 297 to 281.

The narrower case cut average individual relative conductivity error 0.107% and average flow RMSE from 265.82 to 263.84 m³/s. Absolute mean conductivity RMSE rose from 433.93 to 434.03 µS/cm. On five matched sites over three dates it won 13 of 15 against QUAL at 603.32 versus 616.17. The original won 10 of 15 at 607.94. The wider case won 13 at 593.90.

Holding lost 98 and 99 of 231 comparisons versus 96 before. Two station windows failed for the smaller opening, both at Dutch Slough on the last start. Days 11–14 worsened by 6.07% and day 14 by 6.02%. With restored records the maximum loss reached 6.11%. The median-width alternative failed 71 windows.

## Physics

The tidal channel may occupy only a small fraction of the apparent water plane. A deep, continuous path is stronger evidence than a continuous patch of color.

## Prediction

The wider route improved matched flow more but produced many conductivity losses away from the primary sites. Results depend on how open water is defined.

## Decision

Keep the minimum opening for investigation, with the original model in place.

## Limitations

The two image dates do not measure depth, friction or discharge. The width is a bound from mapped depth ranks, not a hydraulic calibration.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-corridor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-corridor-20261229.json)
