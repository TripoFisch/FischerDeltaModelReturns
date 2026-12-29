# Can the preceding tidal current carry momentum into the next reversal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-wake-reversal-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping some memory of incoming flow reversed the small loss from the steady calculation.

## Question

A steady map forgets the preceding tide. Could the sign of approach differ from the instantaneous junction flows?

## Method

Alternative to instantaneous assignment. Use the recent signed flow through each port and its subreach velocity to define a relaxation time from the approach length and speed. Keep net incoming and outgoing water fixed. Retain current routing only where the relaxed sign still supports it. Compare with a symmetric about-slack mixing limit and a finite travel delay. The three directions use the same geographic input and disjoint station evidence. Assess adverse changes and lost signal at slack. No future observation enters the routing.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Recent current, extra mixing near reversal and travel delay reduced mean relative conductivity error by 0.00255%, 0.00286% and 0.00274%. The corresponding week-two changes were reductions of 0.00346%, 0.00388% and 0.00372%.

The slack variant moved mean station RMSE from 433.925 to 433.918 µS/cm. There were no station losses over 5% in the seven windows. The 17 recovered sites improved by about 0.00010% on average.

The stricter QUAL result was 607.90 versus 616.17 µS/cm and 10 of 15 wins. The steady-reading result stayed at 96 of 231.

## Physics

Current history provides a possible sign for residual momentum. These rules preserve water flows and do not solve the two-dimensional momentum equations.

## Prediction

No measurable lead over the simpler angle rule has been established. Neither method has an independent test here.

## Decision

Keep the simpler angle trial as the reference for further research. Leave the released mixing unchanged.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-wake-reversal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-wake-reversal-20261229.json)
