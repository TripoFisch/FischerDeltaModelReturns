# Does a vegetated wetland transmit the tides like an open channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-wetland-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

More drag won at one or two extra DSM2 comparisons. Across the Delta it increased both flow and salt errors.

## Question

The two weakly supported westward paths differ sharply in visible open water. Does unresolved vegetation resistance alter the tide or transport of salt?

## Method

Screen a vegetation resistance envelope on 301, then both 301 and 296, separately from any storage changes. Constrain it with an existing marsh roughness in the source network or published guidance. Preserve wetted cross sections. Rerun the hydraulic warm-up and the six coupled periods, trace effects on Broad Slough and the two lower mouths, measure all flow and conductivity stations and compare with matched QUAL.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

The unchanged run reproduced earlier water and salt. The maximum relative tracer budget error across the three runs on six starts was under 5 × 10⁻⁸.

At 233 gauge and launch pairs the mean conductivity RMSE rose from 433.93 to 434.05 µS/cm with more resistance on channel 301 alone and to 434.94 with both links. One and 46 gauge windows respectively lost more than 5%. Whole-window discharge RMSE increased from 265.82 to 266.04 and 266.56 m³/s.

The five-site QUAL comparison moved from 10 wins of 15 to 11 and 12. The combined trial still averaged 610.23 against 616.17 µS/cm. Wins over the last reading fell from 96 to 95 of 231. The recovered November sites also worsened.

## Physics

Resistance alone slows exchange through a vegetated opening without resolving the distinction between storage and moving water. Gate settings or adaptive steps can respond to the changed state.

## Prediction

The extra narrow wins conceal larger losses elsewhere. The worst full-period decline was at Dutch Slough in October.

## Decision

Reject both uniform increases. Test a narrow moving core and connected storage separately.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-wetland-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-wetland-20261229.json)
