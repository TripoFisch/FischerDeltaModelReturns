# Does a broad entrance change the exchange between rivers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-entrance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A wider route helped some comparison stations, with extensive losses elsewhere.

## Question

The north bank is a wide lake opening, while most of the simulated storage lies in transverse channel 297. Does distributing its existing area on the north-south route change the water delivered at Antioch?

## Method

Measure shore-normal widths across the northern opening and section volumes in the elevation model. Transfer a physically bounded share of storage from 297 to 281 by splitting the donor section and adding in parallel. Include a zero transfer. Keep the compound storage curve, control for the change of initial volume and separate drag from storage wherever possible. Screen small and large shares bracketed by the footprint. Test full-network consequences with common controls. Do not impose the historical flow ratio.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

The 35% transfer reduced average relative conductivity error by 0.445% and improved 100 of 231 comparisons against holding, up from 96. Mean discharge RMSE fell from 265.82 to 258.55 m³/s. On the better aligned locations it won 13 of 15 QUAL comparisons with 578.85 versus 616.17 µS/cm.

Mean conductivity RMSE in measured units across 233 station starts instead rose from 433.93 to 435.18 µS/cm. There were 194 station windows over the 5% loss limit. The restored DSJ observations exposed a late loss of about 24%. With 80% transferred there were 197 vetoes.

The zero transfer exactly reproduced the paired control. The equal-stage summed storage curve agreed to rounding. Different starting surfaces could still shift inventory by up to 71,861 or 164,253 m³. The mapped width does not determine how much storage to move.

## Physics

Openings on the order of 630 and 1,340 m change exchange substantially, but replacing a lake with a single enlarged straight route can misplace water.

## Prediction

A better small comparator panel and average relative result coexist with worse absolute error over the larger panel.

## Decision

Reject both redistributions. Check a much narrower footprint, stage-dependent benches and an independent route.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-entrance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-entrance-20261229.json)
