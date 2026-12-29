# Can the lake carry throughflow only at higher stages?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-overbank-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Moving only the upper part of the section improved several averages but hurt more station windows.

## Question

A constant fraction can send deep channel flow across dry shallows. Would preserving the transverse low-flow section and only reallocating elevated shoal capacity reduce the conflict?

## Method

At each surveyed knot, transfer 35% of the width and perimeter above a low bench. Apply a linear 0.5 m transition starting at model stages 0 m and 0.5 m. Linearly interpolate the fractional share times width at the section knots, retaining the complement on 297. Maintain total reference volume at every level and transfer restart salt by the share of original inventory moved at initial stage. Separately try a velocity-restricted shoal whose moving width follows the active depth of a second section under a common water surface. Do not infer datum alignment from percent wet area.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

A 35% width ramp beginning at 0 or 0.5 m improved average relative error by 0.599% and 0.438%. Mean conductivity RMSE changed from 433.93 to 433.76 and 433.24 µS/cm. Flow changed from 265.82 to 261.42 and 263.72 m³/s.

The two alternatives beat holding in 99 and 98 of 231 cases. They beat QUAL in 13 of 15 each, at 585.52 and 590.75 µS/cm against 616.17. Losses over 5% appeared in 115 and 30 station windows. Restored maximum losses were 21.18% and 14.89%.

The three-section check preserved the combined storage curve to below a millionth of a cubic meter. The separate perimeter tests are recorded under parallel conveyance. Restricted moving widths have their own screened experiment.

## Physics

A wide upper bench changes travel time and storage together. The pressure response is different from adding resistance to a narrow path.

## Prediction

The smaller average error failed to protect the more vulnerable gauges. The same-stage volume identity does not remove the initial effect of different stages on the two paths.

## Decision

Reject both 35% bench transfers, retain the storage tests.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-overbank-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-overbank-20261229.json)
