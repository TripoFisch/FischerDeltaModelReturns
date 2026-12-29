# Can projection onto the new initial stage-volume curve remove a geometry artifact?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-circuit-balance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Conserving salt and uniform-stage capacity does not ensure identical initial water.

## Question

Moving storage between links that start at different stages can change the initial volume even under exact uniform-stage conservation. Can matching the original initial volume retain a real flow improvement?

## Method

At October 3 measure the difference in initial water across the edited pair under observed initial surface gradients. Retain the two entrance levels exactly and vary only the degrees of freedom allowed by continuity. Compare linear surface to mass-preserving interior elevation where the solver accepts an independent interior stage. Test the closest alternative of moving the new flow state only. If inconsistent, reject the conversion or explicitly bound the induced restart perturbation across the six starts. No sea or channel boundary correction.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

In the October 3 replay a 7.37 cm difference between the two upstream surfaces led to about 38,959 m³ extra water in the long 35% case. At 0.04%, 0.2% and 1% the differences were 44.5, about 223 and about 1,113 m³.

The 1% start across six dates ranged from 676 m³ less to 2,057 more. The model exposes only two end elevations for this added reach. Zeroing the new current changed mean station differences at 0.2% by less than 0.001 µS/cm.

## Physics

Transferring the same share of salt mass cannot balance the water when the new inlet starts at a different stage. A midpoint section is not an independently initialized water elevation.

## Prediction

A clean equal-volume contrast at nonuniform stage was unavailable.

## Decision

Withhold a physical interpretation of the slight gain. Do not alter sea level or an endpoint to force equal volume.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-circuit-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-circuit-balance-20261229.json)
