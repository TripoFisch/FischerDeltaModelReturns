# Does a distant valve change the answer to a marsh experiment?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-step-response-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Numerical switching explains a small part of the disturbance, while both vegetation trials still fail.

## Question

Small edits to Sherman changed adaptive step counts and many solver settings during the August replay. A distant hydraulic switch may be confounding the comparison.

## Method

Repeat unedited, 301-only and two-path roughness on the previously studied minimum-residual one-way law, using the same six initial states and first reproducing the released solver at unity. Track signed one-way residuals, changes in hydraulic input hashes, refinement, local gross and net exchange and all station scores, with the control appropriate to each law. Use the stabilized numerical control to isolate subsequent storage and circuit experiments. Treat any law-dependent benefit as uncertain. No change to gate operations for this test.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

The unity build reproduced all six original water and concentration arrays exactly. Against the alternative minimum rule 33 of 36,288 endpoints exceeded the residual tolerance and two had disallowed reverse flow. With the alternative rule in use neither check failed.

Changing only the one-way rule shifted average relative conductivity error by +0.00046% and week two by +0.00197%. It kept 96 wins against 231 held readings. With its own paired baseline the 301 and two-crossing roughness trials worsened the primary average by 0.099% and 0.439% and exceeded the 5% rule in one and 46 windows.

## Physics

A switch at a distant valve can perturb refinement and control history. A new solver build with no new physics gives identical output.

## Prediction

The alternative valve is useful for paired diagnosis. It has no demonstrated water-quality advantage.

## Decision

Retain the minimum rule as a research control only. Preserve the public solver.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-step-response-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-step-response-20261229.json)
