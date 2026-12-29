# Does the west route store water without passing it straight through?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-shallow-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Leaving water in storage while narrowing the active strips worsened the regional result.

## Question

Can changing the distribution of conveyance within the existing marsh cross sections reproduce obstructed marsh storage without adding water?

## Method

Alternative to friction alone. Use the two-date vegetation mask for relative support and test a narrow flowing cross section with the same water inventory and a zero-exchange-change control. Screen 301 only and both western crossings. Keep geometry uncertainty explicit. If the section API cannot distinguish wetted storage from conveyance, implement in an isolated solver or report the limitation.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

The imaged open-water fractions gave approximately 18% for 301 and 53% for 296. The two scenarios increased mean relative conductivity error by 0.146% and 0.387% against the original control. Week two degraded by 0.166% and 0.456%.

One and 29 station windows respectively crossed the 5% loss threshold. Wins against the held reading stayed at 96 or fell to 95 of 231. Although the five-site QUAL counts rose to 11 or 12 of 15, flow errors rose. The paired minimum-law checks agree on the direction.

## Physics

Open water and effective conveyance need not have the same width. Removing momentum area while preserving stored water is a stronger intervention than a friction adjustment.

## Prediction

Both scenarios had adverse effects away from the selected paths. The numerical controls do not rescue them.

## Decision

Reject the constant active strip. Treat the remote-sensing fractions as evidence for field work.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-shallow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-shallow-20261229.json)
