# Does the way we spread tidal exchange along the cut matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-distributed-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The three original 100 m openings already cover the surveyed main cut at native resolution.

## Question

A 300 m opening at one node could load the wrong side of a junction. The repaired pool is absent in much of the historical group.

## Method

For the missing historical cases compare the independently measured port center with modeled port locations. In the native block distribute the contiguous western cut across its two bounding nodes only if the measured upper part is nearer to node 256. Preserve area, resistance, underlying cells, number of faces, roughness and levels. Separately test the independently measured width where supported. Each needs the same full-replay and no-duplicate controls.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

A fourth face would represent about 400 m versus a measured continuous 300 to 320 m. The center of the main opening and the centers of the low existing faces are all closer to node 260.

The 20 m near-fork patch cannot support a separate 100 m native face without additional survey evidence. It is separated from the main opening by over 650 m of higher ground along the cross sections.

## Physics

Moving one full face to node 256 would create another large connection in the wrong place.

## Prediction

The measured-width and split-node entry conditions were both unmet. No duplicate test or predicted gain.

## Decision

Reject both edits at this resolution and retain the native trial as the control for future geometry work.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-distributed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-walnut-distributed-20261229.json)
