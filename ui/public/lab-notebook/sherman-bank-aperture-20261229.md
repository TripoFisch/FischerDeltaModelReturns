# Does a narrow high bench give an independent alternative to an all-depth connection?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-bank-aperture-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A narrow elevated margin passes the numerical screens. A wider version improves more gauges against DSM2 but fails the extra station check.

## Question

An all-depth width derived from an optical footprint can exaggerate the opening at low water. Would matching the deeper elbow while keeping shoal storage above the mapped bench reduce the conflict?

## Method

Combine the existing positive-mask minimum and median widths with the original two elevated-bench heights, 0 and 0.5 m in native section coordinates. Keep all four combinations. Separately check a wider mean-stage opening with the imagery-supported central depth and a ramp from −1 to −0.5 m. Require total storage at uniform stage and explicit mass transfer. Full hydraulic controls and reruns without retuning the width.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

Moving 3.75% of the upper width between reaches 297 and 281 from 0.5 to 1.0 m in section coordinates lowered mean station-relative conductivity error 0.082% over 233 comparisons and 0.095% in week two. Matched five-site wins went from 10 to 11 of 15. Typical absolute scale barely moved, with average station error 433.93 to 433.66 µS/cm.

The 10.11% elevated alternative won 13 of 15, but the recovered panel worsened by 0.0042%. The two lower benches and the deep connection exceeded the 5% station tolerance in one, six and 58 periods respectively.

## Physics

Shared high-stage storage is compatible with the measured footprint. The elevations remain hypothetical. The wider transfer changed operating steps and cannot determine a true bank elevation.

## Prediction

The narrow elevated case also passes against the minimum-flow control and improves 10 of the 17 restored sites. Mean discharge error rises slightly, from 265.83 to 265.88 m³/s. Holding steady still wins 135 of 231 conductivity pairs.

## Decision

Retest only the narrow geometry with a separate salt analysis. Do not promote a width inferred from these six dates.

## Limitations

An optical width is a horizontal constraint. Its submerged aperture and vertical datum remain unmeasured.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-bank-aperture-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-bank-aperture-20261229.json)
